"""Surgical phase recognition.

Stub implementation returning mock phases.
Replace with real temporal model (TeCNO, Trans-SVNet, etc.) when ready.
"""


async def recognize_phase(image_bytes: bytes) -> dict:
    """Recognize the current surgical phase from a frame.

    Returns:
      - phase: phase name
      - confidence: 0-1

    Standard cholecystectomy phases (Cholec80):
      1. Preparation
      2. Calot Triangle Dissection
      3. Clipping and Cutting
      4. Gallbladder Dissection
      5. Gallbladder Packaging
      6. Cleaning and Coagulation
      7. Gallbladder Retraction
    """
    # TODO: Replace with real inference
    # Phase recognition typically needs temporal context (sequence of frames),
    # not just a single frame. For single-frame mode, return best guess.
    # For video mode, accumulate features and run a temporal model.

    return {
        "phase": "Calot Triangle Dissection",
        "phase_id": 2,
        "confidence": 0.78,
    }
