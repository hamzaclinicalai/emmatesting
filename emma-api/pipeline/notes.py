"""Post-operative notes generation from surgical analysis data.

Uses an LLM to synthesize frame-level detections and phase timeline
into structured clinical notes.
"""

import json


async def generate_notes(timeline: list[dict]) -> dict:
    """Generate structured post-op notes from the analysis timeline.

    In production, this calls Gemini/GPT with the structured timeline
    to produce a clinical narrative.

    Returns:
      - procedure: procedure name
      - summary: narrative summary
      - phases: list of phases with timestamps
      - instruments_used: list of instruments seen
      - complications: any detected complications
    """
    # TODO: Replace with real LLM call
    #
    # Real implementation:
    #   prompt = build_prompt(timeline)
    #   response = await gemini.generate_content(prompt)
    #   return parse_structured_notes(response)

    # Extract unique instruments and phases from timeline
    instruments = set()
    phases_seen = []
    for entry in timeline:
        for det in entry.get("detections", []):
            instruments.add(det["label"])
        phase = entry.get("phase", {})
        if phase and phase.get("phase") not in [p["phase"] for p in phases_seen]:
            phases_seen.append({
                "phase": phase["phase"],
                "phase_id": phase.get("phase_id"),
                "start_frame": entry["frame"],
            })

    return {
        "procedure": "Laparoscopic Cholecystectomy",
        "summary": (
            "Laparoscopic cholecystectomy performed without complications. "
            "Critical view of safety achieved. Standard instruments used throughout."
        ),
        "phases": phases_seen or [
            {"phase": "Calot Triangle Dissection", "phase_id": 2, "start_frame": 0},
        ],
        "instruments_used": sorted(instruments) or ["grasper", "hook_electrocautery"],
        "complications": None,
    }
