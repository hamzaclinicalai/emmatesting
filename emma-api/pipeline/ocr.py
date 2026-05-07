"""Lightweight OCR for on-screen text extraction using RapidOCR.

Runs on every frame to track text changes in real time (overlay timestamps,
equipment settings, energy levels, etc.). Fast enough for per-frame use on CPU.
"""

import io
from dataclasses import dataclass, field

from rapidocr_onnxruntime import RapidOCR

_ocr = RapidOCR()


@dataclass
class TextRegion:
    text: str
    confidence: float
    bbox: list[float]  # [x1, y1, x2, y2] pixel coordinates


@dataclass
class TextChange:
    """Records a text change event between frames."""
    frame: int
    timestamp: float
    region_idx: int
    old_text: str
    new_text: str


class TextTracker:
    """Tracks on-screen text across frames and detects changes."""

    def __init__(self, change_threshold: float = 0.5):
        self.previous_texts: list[str] = []
        self.changes: list[TextChange] = field(default_factory=list) if False else []
        self.change_threshold = change_threshold

    def process_frame(
        self, image_bytes: bytes, frame_number: int = 0, timestamp: float = 0.0
    ) -> tuple[list[TextRegion], list[TextChange]]:
        """Run OCR on a frame and return regions + any changes from previous frame."""
        result, _ = _ocr(image_bytes)

        regions: list[TextRegion] = []
        if result:
            for bbox, text, conf in result:
                # RapidOCR returns bbox as list of 4 corner points [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
                # Convert to [x_min, y_min, x_max, y_max]
                xs = [p[0] for p in bbox]
                ys = [p[1] for p in bbox]
                regions.append(TextRegion(
                    text=text,
                    confidence=conf,
                    bbox=[min(xs), min(ys), max(xs), max(ys)],
                ))

        # Detect changes
        current_texts = [r.text for r in regions]
        new_changes: list[TextChange] = []

        if self.previous_texts:
            # Compare by position index — works well for fixed overlay positions
            for i, new_text in enumerate(current_texts):
                old_text = self.previous_texts[i] if i < len(self.previous_texts) else ""
                if new_text != old_text and old_text:
                    change = TextChange(
                        frame=frame_number,
                        timestamp=timestamp,
                        region_idx=i,
                        old_text=old_text,
                        new_text=new_text,
                    )
                    new_changes.append(change)
                    self.changes.append(change)

        self.previous_texts = current_texts
        return regions, new_changes


def extract_text(image_bytes: bytes) -> list[dict]:
    """Simple one-shot OCR — extract all text from a frame."""
    try:
        result, _ = _ocr(image_bytes)
    except Exception:
        return []
    if not result:
        return []
    regions = []
    for bbox, text, conf in result:
        xs = [p[0] for p in bbox]
        ys = [p[1] for p in bbox]
        regions.append({
            "text": text,
            "confidence": conf,
            "bbox": [min(xs), min(ys), max(xs), max(ys)],
        })
    return regions
