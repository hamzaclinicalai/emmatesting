"""Surgical instrument detection.

Stub implementation returning mock detections.
Replace with real model inference (YOLO, DETR, etc.) when ready.
"""


async def detect_instruments(image_bytes: bytes) -> list[dict]:
    """Detect surgical instruments in a frame.

    Returns a list of detections, each with:
      - label: instrument name
      - confidence: 0-1
      - bbox: [x1, y1, x2, y2] normalized 0-1
    """
    # TODO: Replace with real inference
    # e.g. YOLO ultralytics, ONNX Runtime, or cloud vision API
    #
    # Real implementation would look like:
    #   image = Image.open(io.BytesIO(image_bytes))
    #   results = model(image)
    #   return [{"label": r.label, "confidence": r.conf, "bbox": r.xyxyn} for r in results]

    return [
        {
            "label": "grasper",
            "confidence": 0.92,
            "bbox": [0.15, 0.30, 0.45, 0.70],
        },
        {
            "label": "hook_electrocautery",
            "confidence": 0.87,
            "bbox": [0.55, 0.25, 0.80, 0.65],
        },
    ]
