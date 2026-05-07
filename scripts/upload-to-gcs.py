#!/usr/bin/env python3
"""Upload a video to GCS and cache the URI for reuse by the Tauri app.

Usage:
    python3 scripts/upload-to-gcs.py path/to/video.mp4

The script uploads the video to the GCS staging bucket (configured via
emma-api/.env) and writes the gs:// URI + duration to a cache file at
.gcs-cache.json in the project root. The Tauri frontend reads this cache
to skip re-uploading on subsequent analysis runs.

Re-running with the same file path overwrites the previous cache entry.
"""

import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

# Resolve project paths
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
EMMA_API_DIR = PROJECT_ROOT / "emma-api"
CACHE_FILE = PROJECT_ROOT / ".gcs-cache.json"

# Load env from emma-api/.env
def load_env():
    env_file = EMMA_API_DIR / ".env"
    if not env_file.exists():
        print(f"Error: {env_file} not found", file=sys.stderr)
        sys.exit(1)
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        # Resolve relative paths against emma-api dir
        if key == "GOOGLE_APPLICATION_CREDENTIALS" and not Path(value).is_absolute():
            value = str(EMMA_API_DIR / value)
        os.environ.setdefault(key, value)


def get_duration(file_path: str) -> float:
    """Get video duration via ffprobe."""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", file_path],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def get_mime_type(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    return {
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".avi": "video/x-msvideo",
        ".mkv": "video/x-matroska",
        ".webm": "video/webm",
    }.get(ext, "video/mp4")


def upload_to_gcs(file_path: str, bucket: str, project: str) -> str:
    """Upload file to GCS, return gs:// URI."""
    from google.cloud import storage

    ext = Path(file_path).suffix
    blob_name = f"emma-uploads/{uuid.uuid4()}{ext}"
    gcs_uri = f"gs://{bucket}/{blob_name}"

    print(f"Uploading {file_path} -> {gcs_uri}")
    client = storage.Client(project=project)
    bucket_obj = client.bucket(bucket)
    blob = bucket_obj.blob(blob_name)
    blob.upload_from_filename(file_path, content_type=get_mime_type(file_path), timeout=900)
    print("Upload complete.")
    return gcs_uri


def load_cache() -> dict:
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text())
    return {}


def save_cache(cache: dict):
    CACHE_FILE.write_text(json.dumps(cache, indent=2) + "\n")


def main():
    if len(sys.argv) < 2:
        print(f"Usage: python3 {sys.argv[0]} <video-file>", file=sys.stderr)
        sys.exit(1)

    file_path = str(Path(sys.argv[1]).resolve())
    if not Path(file_path).exists():
        print(f"Error: {file_path} not found", file=sys.stderr)
        sys.exit(1)

    load_env()

    bucket = os.environ.get("GCS_STAGING_BUCKET")
    project = os.environ.get("VERTEX_PROJECT")
    if not bucket or not project:
        print("Error: GCS_STAGING_BUCKET and VERTEX_PROJECT must be set in emma-api/.env", file=sys.stderr)
        sys.exit(1)

    # Get duration
    print("Getting video duration...")
    duration = get_duration(file_path)
    print(f"Duration: {duration:.2f}s")

    # Upload
    gcs_uri = upload_to_gcs(file_path, bucket, project)

    # Cache
    cache = load_cache()
    cache[file_path] = {
        "gcs_uri": gcs_uri,
        "duration": duration,
        "filename": Path(file_path).name,
    }
    save_cache(cache)

    print(f"\nCached to {CACHE_FILE}")
    print(f"  path:     {file_path}")
    print(f"  gcs_uri:  {gcs_uri}")
    print(f"  duration: {duration:.2f}s")


if __name__ == "__main__":
    main()
