"""Basic API tests."""

import io
import pytest
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def _make_test_image() -> io.BytesIO:
    """Create a minimal valid PNG image for testing."""
    from PIL import Image
    img = Image.new("RGB", (100, 100), color=(128, 128, 128))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def test_analyze_frame():
    image = _make_test_image()
    resp = client.post(
        "/analyze/frame",
        files={"file": ("frame.png", image, "image/png")},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "detections" in data
    assert "phase" in data
    assert "text" in data
    assert len(data["detections"]) > 0
    assert data["phase"]["phase"] is not None


def test_analyze_video_creates_job():
    fake_video = io.BytesIO(b"\x00" * 1000)
    resp = client.post(
        "/analyze",
        files={"file": ("test.mp4", fake_video, "video/mp4")},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "job_id" in data
    assert data["status"] == "processing"
