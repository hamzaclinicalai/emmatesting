import asyncio
import json
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from pipeline.extract import extract_frames
from pipeline.detect import detect_instruments
from pipeline.phases import recognize_phase
from pipeline.ocr import extract_text, TextTracker

app = FastAPI(title="EMMA API", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = logging.getLogger(__name__)


@dataclass
class Job:
    """In-memory job with an event log for SSE streaming.

    Events are appended to a list and a condition is notified.
    Each SSE connection tracks its own cursor so reconnections
    replay missed events — no data is lost.
    """
    status: str = "processing"
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    progress: Optional[dict] = None
    result: Optional[dict] = None
    error: Optional[str] = None
    events: list = field(default_factory=list)
    _event_ready: asyncio.Event = field(default_factory=asyncio.Event)


# In-memory job store (swap for Redis/Firestore in prod)
jobs: dict[str, Job] = {}


GCS_CACHE_FILE = Path(__file__).resolve().parent.parent / ".gcs-cache.json"


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/gcs-cache")
async def get_gcs_cache():
    """Return the GCS upload cache for skip-upload fast paths."""
    if GCS_CACHE_FILE.exists():
        return json.loads(GCS_CACHE_FILE.read_text())
    return {}


@app.post("/analyze/frame")
async def analyze_frame(file: UploadFile = File(...)):
    """Analyze a single frame. Used by the desktop app for live demo mode."""
    image_bytes = await file.read()

    detections = await detect_instruments(image_bytes)
    phase = await recognize_phase(image_bytes)
    text_regions = extract_text(image_bytes)

    return {
        "detections": detections,
        "phase": phase,
        "text": text_regions,
    }


@app.post("/analyze")
async def analyze_video(
    background_tasks: BackgroundTasks,
    file: Optional[UploadFile] = File(None),
    procedure: Optional[str] = Form(None),
    gcs_uri: Optional[str] = Form(None),
    duration: Optional[float] = Form(None),
    local_path: Optional[str] = Form(None),
):
    """Submit a full video for analysis. Returns a job ID for polling/streaming.

    Three input modes (checked in order):
    1. gcs_uri + duration: video already in GCS — fastest, no upload needed.
    2. local_path: read file from local disk — skips blob transfer over HTTP.
    3. file upload: traditional multipart upload — slowest for large files.
    """
    job_id = str(uuid.uuid4())
    jobs[job_id] = Job()

    if gcs_uri and duration and procedure:
        # Fast path: skip upload, use pre-staged GCS video
        background_tasks.add_task(
            _process_video_ltsm, job_id, None, procedure,
            gcs_uri=gcs_uri, duration_override=duration,
        )
        return {"job_id": job_id, "status": "processing"}

    if local_path and procedure:
        # Local path: read directly from disk — no blob transfer needed
        p = Path(local_path)
        if not p.exists():
            return {"error": f"File not found: {local_path}"}, 400
        background_tasks.add_task(_process_video_ltsm, job_id, str(p), procedure, cleanup=False)
        return {"job_id": job_id, "status": "processing"}

    if not file:
        return {"error": "Either file upload, local_path, or gcs_uri+duration required"}, 400

    # Save upload to temp file
    tmp = NamedTemporaryFile(delete=False, suffix=Path(file.filename or "video.mp4").suffix)
    tmp.write(await file.read())
    tmp.flush()

    if procedure:
        background_tasks.add_task(_process_video_ltsm, job_id, tmp.name, procedure)
    else:
        background_tasks.add_task(_process_video_legacy, job_id, tmp.name)

    return {"job_id": job_id, "status": "processing"}


@app.get("/analyze/{job_id}")
async def get_job(job_id: str):
    """Poll for job results."""
    job = jobs.get(job_id)
    if not job:
        return {"error": "job not found"}, 404

    resp: dict = {"status": job.status}
    if job.progress:
        resp["progress"] = job.progress
    if job.result:
        resp.update(job.result)
    if job.error:
        resp["error"] = job.error
    return resp


@app.get("/analyze/{job_id}/stream")
async def stream_job(job_id: str):
    """SSE stream for real-time job events."""
    job = jobs.get(job_id)
    if not job:
        return {"error": "job not found"}, 404

    async def event_generator():
        cursor = 0
        try:
            while True:
                # Yield any events we haven't sent yet
                while cursor < len(job.events):
                    event = job.events[cursor]
                    cursor += 1
                    event_type = event.get("type", "message")
                    data = json.dumps(event.get("data", {}))
                    yield f"event: {event_type}\ndata: {data}\n\n"
                    if event_type in ("complete", "error"):
                        return

                # All caught up — clear the flag and wait for new events
                job._event_ready.clear()
                # Re-check after clearing to avoid missing events pushed between
                # the while-loop exit and the clear() call
                if cursor < len(job.events):
                    continue
                try:
                    await asyncio.wait_for(job._event_ready.wait(), timeout=60.0)
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
        except asyncio.CancelledError:
            pass

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


def _push_event(job: Job, event_type: str, data: dict):
    """Append an SSE event to the job log and wake all waiting stream generators."""
    job.events.append({"type": event_type, "data": data})
    job._event_ready.set()


async def _process_video_ltsm(
    job_id: str,
    video_path: Optional[str],
    procedure: str,
    gcs_uri: Optional[str] = None,
    duration_override: Optional[float] = None,
    cleanup: bool = True,
):
    """LTSM tiered video analysis pipeline via Vertex AI Gemini."""
    job = jobs[job_id]
    try:
        from pipeline.ltsm.client import GeminiClient
        from pipeline.ltsm.orchestrator import LTSMOrchestrator

        def progress_callback(phase: str, current: int, total: int, message: str):
            job.progress = {
                "phase": phase,
                "current": current,
                "total": total,
                "message": message,
            }
            _push_event(job, "progress", job.progress)

        def result_callback(tier: str, index: int, result: dict):
            _push_event(job, "tier_result", {
                "tier": tier,
                "index": index,
                "result": result,
            })

        client = GeminiClient(verbose=True)
        orchestrator = LTSMOrchestrator(client, procedure_type=procedure)

        result = await orchestrator.analyze(
            video_path=video_path or "",
            gcs_uri=gcs_uri,
            duration_override=duration_override,
            progress_callback=progress_callback,
            result_callback=result_callback,
        )

        job.status = "complete"
        job.result = result
        _push_event(job, "complete", result)

    except Exception as e:
        import traceback
        traceback.print_exc()
        logger.exception(f"LTSM analysis failed for job {job_id}")
        job.status = "error"
        job.error = str(e)
        _push_event(job, "error", {"error": str(e)})
    finally:
        if video_path and cleanup:
            Path(video_path).unlink(missing_ok=True)


async def _process_video_legacy(job_id: str, video_path: str):
    """Legacy frame-by-frame video analysis pipeline."""
    job = jobs[job_id]
    try:
        # 1. Extract keyframes
        frames = await extract_frames(video_path)

        # 2. Run detection + OCR on each frame
        all_detections = []
        phases = []
        text_tracker = TextTracker()
        for i, frame_bytes in enumerate(frames):
            det = await detect_instruments(frame_bytes)
            phase = await recognize_phase(frame_bytes)
            text_regions, text_changes = text_tracker.process_frame(
                frame_bytes, frame_number=i, timestamp=i * 1.0
            )
            all_detections.append({
                "frame": i,
                "detections": det,
                "phase": phase,
                "text": [{"text": r.text, "bbox": r.bbox} for r in text_regions],
                "text_changes": [
                    {"old": c.old_text, "new": c.new_text, "frame": c.frame}
                    for c in text_changes
                ],
            })
            phases.append(phase)

        result = {
            "frame_count": len(frames),
            "timeline": all_detections,
            "text_changes": [
                {"old": c.old_text, "new": c.new_text, "frame": c.frame, "timestamp": c.timestamp}
                for c in text_tracker.changes
            ],
        }
        job.status = "complete"
        job.result = result
    except Exception as e:
        job.status = "error"
        job.error = str(e)
    finally:
        Path(video_path).unlink(missing_ok=True)
