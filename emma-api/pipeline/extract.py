"""Frame extraction from video files using ffmpeg."""

import asyncio
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


async def extract_frames(
    video_path: str,
    fps: float = 1.0,
    max_frames: int = 120,
) -> list[bytes]:
    """Extract frames from a video at the given FPS rate.

    Returns a list of JPEG-encoded frame bytes.
    """
    with TemporaryDirectory() as tmpdir:
        out_pattern = str(Path(tmpdir) / "frame_%05d.jpg")

        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-vf", f"fps={fps}",
            "-frames:v", str(max_frames),
            "-q:v", "2",
            out_pattern,
            "-y",
            "-loglevel", "error",
        ]

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _, stderr = await proc.communicate()

        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {stderr.decode()}")

        frame_files = sorted(Path(tmpdir).glob("frame_*.jpg"))
        return [f.read_bytes() for f in frame_files]
