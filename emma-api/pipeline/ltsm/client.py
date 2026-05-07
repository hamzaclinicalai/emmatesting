"""Vertex AI Gemini wrapper with retry, JSON parsing, and video management."""

import asyncio
import json
import logging
import re
import warnings
from typing import Any, Callable, Optional

from google import genai
from google.genai import types

from config import TIMING, VERTEX_PROJECT, VERTEX_LOCATION, GCS_STAGING_BUCKET
from pipeline.ltsm.tokens import TokenTracker
from pipeline.ltsm.windows import VideoSource, get_mime_type

from google.cloud import storage as gcs

# Suppress warnings about "thought_signature" from thinking models
warnings.filterwarnings("ignore", message=".*non-text parts.*thought_signature.*")

logger = logging.getLogger(__name__)


class GeminiClient:
    """Vertex AI Gemini wrapper with retry, token tracking, and video management."""

    def __init__(
        self,
        project: Optional[str] = None,
        location: Optional[str] = None,
        token_tracker: Optional[TokenTracker] = None,
        verbose: bool = False,
    ):
        proj = project or VERTEX_PROJECT
        loc = location or VERTEX_LOCATION
        if not proj:
            raise ValueError(
                "Vertex project required. Set VERTEX_PROJECT env var or pass project parameter."
            )

        self.client = genai.Client(vertexai=True, project=proj, location=loc)
        self.token_tracker = token_tracker or TokenTracker()
        self.verbose = verbose

        self.max_concurrent = TIMING["MAX_CONCURRENT_REQUESTS_VERTEX"]
        self.batch_delay = TIMING["BATCH_DELAY_MS_VERTEX"] / 1000
        self.max_retries = TIMING["MAX_RETRIES"]
        self.retry_base_delay = TIMING["RETRY_BASE_DELAY_MS"] / 1000

    def log(self, message: str):
        """Log message if verbose mode is enabled."""
        if self.verbose:
            print(f"[LTSM] {message}", flush=True)
            logger.info(f"[LTSM] {message}")

    def track_usage(self, response, model: str, tier: str = ""):
        """Extract and track token usage from a Gemini response."""
        if not hasattr(response, "usage_metadata") or not response.usage_metadata:
            return
        um = response.usage_metadata
        prompt = um.prompt_token_count or 0
        total = um.total_token_count or 0
        thinking = getattr(um, "thoughts_token_count", 0) or 0
        output = total - prompt
        self.token_tracker.add(prompt, output, model, thinking_tokens=thinking, tier=tier)

    def safe_parse_json(self, text: Optional[str], fallback: Optional[dict] = None) -> dict:
        """Safely parse JSON from LLM response, handling truncation."""
        if fallback is None:
            fallback = {}
        if not text:
            return fallback

        try:
            parsed = json.loads(text)
            # Gemini sometimes wraps the response in an array — unwrap it
            if isinstance(parsed, list) and len(parsed) == 1 and isinstance(parsed[0], dict):
                return parsed[0]
            if isinstance(parsed, list) and len(parsed) > 0 and isinstance(parsed[0], dict):
                return parsed[0]
            if isinstance(parsed, dict):
                return parsed
            return fallback
        except json.JSONDecodeError:
            self.log("JSON parse failed, attempting recovery...")

            json_str = text.strip()
            if "```" in json_str:
                match = re.search(r"```(?:json)?\s*([\s\S]*?)```", json_str)
                if match:
                    json_str = match.group(1).strip()

            first_brace = json_str.find("{")
            last_brace = json_str.rfind("}")

            if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
                json_str = json_str[first_brace:last_brace + 1]

                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    repaired = json_str
                    open_braces = repaired.count("{")
                    close_braces = repaired.count("}")
                    open_brackets = repaired.count("[")
                    close_brackets = repaired.count("]")

                    repaired += "]" * (open_brackets - close_brackets)
                    repaired += "}" * (open_braces - close_braces)

                    try:
                        return json.loads(repaired)
                    except json.JSONDecodeError:
                        self.log("JSON repair failed, using fallback")
                        return fallback

            return fallback

    async def with_retry(self, operation: Callable, operation_name: str) -> Any:
        """Retry wrapper with exponential backoff and jitter."""
        import random
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                return await operation()
            except Exception as e:
                last_error = e
                error_msg = str(e)
                is_retryable = any(s in error_msg for s in (
                    "429", "RESOURCE_EXHAUSTED", "quota",
                    "503", "UNAVAILABLE", "overloaded",
                    "500", "INTERNAL", "deadline", "timeout",
                ))

                if not is_retryable:
                    self.log(f"{operation_name} failed (non-retryable): {error_msg}")
                    raise

                if attempt < self.max_retries:
                    delay = self.retry_base_delay * (2 ** (attempt - 1))
                    if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                        delay *= 2
                    # Add jitter to avoid thundering herd
                    delay *= 0.5 + random.random()
                    self.log(f"{operation_name} attempt {attempt}/{self.max_retries} failed, retrying in {delay:.1f}s: {error_msg}")
                    await asyncio.sleep(delay)
                else:
                    self.log(f"{operation_name} failed after {self.max_retries} attempts: {error_msg}")

        raise last_error

    async def generate(
        self,
        model: str,
        contents: list,
        config: types.GenerateContentConfig,
    ):
        """Generate content with the Gemini API."""
        async def operation():
            return await asyncio.to_thread(
                self.client.models.generate_content,
                model=model,
                contents=contents,
                config=config,
            )
        return await operation()

    async def _downscale_video(self, file_path: str) -> tuple[str, bool]:
        """Downscale video to 480p15fps for upload. Returns (path, was_downscaled).

        Uses AMD AMF hardware encoding when available, falls back to libx264.
        Targets small file size — Gemini doesn't need high resolution.
        """
        import subprocess
        import tempfile
        import os

        # Check current resolution and fps
        try:
            probe = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v:0",
                 "-show_entries", "stream=height,r_frame_rate",
                 "-of", "default=noprint_wrappers=1:nokey=1", file_path],
                capture_output=True, text=True, check=True
            )
            lines = probe.stdout.strip().split("\n")
            height = int(lines[0])
            # r_frame_rate is a fraction like "30/1" or "60000/1001"
            fps_parts = lines[1].split("/") if len(lines) > 1 else ["30", "1"]
            fps = round(int(fps_parts[0]) / int(fps_parts[1]))
        except Exception as e:
            self.log(f"Could not probe video: {e}")
            return file_path, False

        if height <= 720 and fps <= 15:
            self.log(f"Video is {height}p {fps}fps, no optimization needed")
            return file_path, False

        self.log(f"Optimizing video from {height}p {fps}fps to 720p 15fps...")
        ext = os.path.splitext(file_path)[1] or ".mp4"
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
        tmp.close()

        # Try hardware encoding first (AMD AMF), fall back to software
        def _transcode_hw():
            subprocess.run(
                ["ffmpeg", "-y", "-hwaccel", "auto", "-i", file_path,
                 "-vf", "scale=-2:720,fps=15",
                 "-c:v", "h264_amf", "-quality", "speed",
                 "-rc", "cbr", "-b:v", "1500k",
                 "-c:a", "aac", "-b:a", "96k",
                 tmp.name],
                capture_output=True, check=True
            )

        def _transcode_sw():
            subprocess.run(
                ["ffmpeg", "-y", "-i", file_path,
                 "-vf", "scale=-2:720,fps=15",
                 "-c:v", "libx264", "-preset", "fast", "-crf", "28",
                 "-c:a", "aac", "-b:a", "96k",
                 tmp.name],
                capture_output=True, check=True
            )

        try:
            await asyncio.to_thread(_transcode_hw)
            self.log("Used AMD AMF hardware encoding")
        except Exception as e:
            self.log(f"Hardware encoding failed ({e}), falling back to software")
            await asyncio.to_thread(_transcode_sw)

        original_size = os.path.getsize(file_path) / (1024 * 1024)
        new_size = os.path.getsize(tmp.name) / (1024 * 1024)
        self.log(f"Optimization complete: {original_size:.0f}MB → {new_size:.0f}MB ({(1 - new_size/original_size) * 100:.0f}% reduction)")

        return tmp.name, True

    async def upload_video(self, file_path: str, progress_callback=None) -> tuple[str, str, float]:
        """Upload video to GCS and return (gcs_uri, blob_name, duration).

        Downscales to 720p if needed to reduce upload time, then uploads to GCS.
        Vertex AI cannot use the GenAI Files API — videos must be on GCS.
        """
        import os
        import uuid

        bucket_name = GCS_STAGING_BUCKET
        if not bucket_name:
            raise ValueError(
                "GCS_STAGING_BUCKET required for Vertex AI video upload. "
                "Set it in .env or as an environment variable."
            )

        # Get duration via ffprobe (before any transcode)
        video_duration_seconds = None
        try:
            import subprocess
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", file_path],
                capture_output=True, text=True, check=True
            )
            video_duration_seconds = float(result.stdout.strip())
        except Exception as e:
            self.log(f"ffprobe failed: {e}")

        if video_duration_seconds is None:
            raise RuntimeError("Unable to get video duration from ffprobe")

        self.log(f"Video duration: {video_duration_seconds}s")

        # Downscale to 720p if needed
        if progress_callback:
            progress_callback("prepare", 0, 1, "Optimizing video...")
        upload_path, was_downscaled = await self._downscale_video(file_path)

        try:
            mime_type = get_mime_type(upload_path)
            blob_name = f"emma-uploads/{uuid.uuid4()}{os.path.splitext(upload_path)[1]}"
            gcs_uri = f"gs://{bucket_name}/{blob_name}"

            self.log(f"Uploading {upload_path} to {gcs_uri} as {mime_type}")
            if progress_callback:
                progress_callback("upload", 0, 1, "Uploading video...")

            def _upload():
                client = gcs.Client(project=VERTEX_PROJECT)
                bucket = client.bucket(bucket_name)
                blob = bucket.blob(blob_name)
                blob.upload_from_filename(upload_path, content_type=mime_type, timeout=900)

            await asyncio.to_thread(_upload)
            self.log(f"GCS upload complete: {gcs_uri}")
        finally:
            # Clean up downscaled temp file
            if was_downscaled:
                import pathlib
                pathlib.Path(upload_path).unlink(missing_ok=True)

        return gcs_uri, blob_name, video_duration_seconds

    async def prepare_video_source(
        self,
        video_path: str,
        gcs_uri: Optional[str] = None,
        duration_override: Optional[float] = None,
        progress_callback=None,
    ) -> VideoSource:
        """Prepare video source - either from local file upload or GCS URI."""
        if gcs_uri:
            mime_type = get_mime_type(gcs_uri)
            if duration_override is None:
                raise ValueError("Duration required when using GCS URI")

            self.log(f"Using GCS URI directly: {gcs_uri} ({duration_override}s)")
            return VideoSource(
                uri=gcs_uri,
                mime_type=mime_type,
                duration_seconds=duration_override,
                is_gcs=True,
                file_name=None
            )

        gcs_uri, blob_name, duration = await self.upload_video(video_path, progress_callback=progress_callback)
        final_duration = duration_override if duration_override else duration

        return VideoSource(
            uri=gcs_uri,
            mime_type=get_mime_type(video_path),
            duration_seconds=final_duration,
            is_gcs=False,
            file_name=blob_name
        )

    async def cleanup_video_source(self, source: VideoSource):
        """Clean up uploaded GCS blob (no-op for user-provided GCS URIs)."""
        if source.is_gcs or not source.file_name:
            return

        try:
            bucket_name = GCS_STAGING_BUCKET
            def _delete():
                client = gcs.Client(project=VERTEX_PROJECT)
                bucket = client.bucket(bucket_name)
                bucket.blob(source.file_name).delete()

            await asyncio.to_thread(_delete)
            self.log(f"Cleaned up GCS blob: gs://{bucket_name}/{source.file_name}")
        except Exception as e:
            self.log(f"Failed to cleanup GCS blob: {e}")
