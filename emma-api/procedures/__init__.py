"""
Procedure-specific prompts and schemas for LTSM analysis.

Each procedure module exports:
- PROCEDURE_NAME: Human-readable name
- PROCEDURE_CONTEXT: Context string injected into prompts
- ACTIVE_THINKING_PROMPT: 15s tier prompt
- DEEP_THOUGHT_PROMPT: 60s tier prompt
- SHORT_TERM_PROMPT: 5min tier prompt
- LONG_TERM_PROMPT: 15min tier prompt
- FINAL_SYNTHESIS_PROMPT: Final video + context synthesis (DEPRECATED for pipelined mode)
- PROCEDURE_SUMMARY_SCHEMA: JSON schema for final output
- JSON schema strings for each tier
- CONSOLIDATION_PROMPT: Phase 1 — consolidate all tier data (text-only)
- VERIFICATION_PROMPT: Phase 2 — verify consolidated report against video (single video pass)
- NARRATIVE_PROMPT: Phase 3 — generate clinical narrative from verified data (text-only)
- MULTIPASS_*_PROMPT: Multi-pass synthesis prompts (DEPRECATED for pipelined mode)
- RECONCILIATION_PROMPT: Reconciliation prompt (DEPRECATED for pipelined mode)
- FINAL_SUMMARY_PROMPT: Final summary prompt (DEPRECATED for pipelined mode)
"""

from . import ortho
from . import endoscopy
from . import cholecystectomy
from . import angiography
from . import general_ortho
from . import general_laparoscopic
from . import general_endoscopy
from . import general_angiography
from . import general_robotic
from . import general_ophthalmic
from . import shoulder_arthroscopy
from . import hip_arthroscopy
from . import ankle_arthroscopy
from . import cartilage_restoration
from . import mako_tka
from . import mako_tha
from . import mako_partial_knee
from . import lap_appendectomy
from . import lap_hernia
from . import lap_colectomy
from . import bronchoscopy
from . import cystoscopy
from . import cataract
from . import vitreoretinal
from . import pocus_cardiac

PROCEDURE_CONFIGS = {
    # Dedicated schemas
    "ortho": ortho,
    "endoscopy": endoscopy,
    "cholecystectomy": cholecystectomy,
    "angiography": angiography,
    "shoulder_arthroscopy": shoulder_arthroscopy,
    "hip_arthroscopy": hip_arthroscopy,
    "ankle_arthroscopy": ankle_arthroscopy,
    "cartilage_restoration": cartilage_restoration,
    "mako_tka": mako_tka,
    "mako_tha": mako_tha,
    "mako_partial_knee": mako_partial_knee,
    "lap_appendectomy": lap_appendectomy,
    "lap_hernia": lap_hernia,
    "lap_colectomy": lap_colectomy,
    "bronchoscopy": bronchoscopy,
    "cystoscopy": cystoscopy,
    "cataract": cataract,
    "vitreoretinal": vitreoretinal,
    # Generic (per-FOU fallback)
    "general_ortho": general_ortho,
    "general_laparoscopic": general_laparoscopic,
    "general_endoscopy": general_endoscopy,
    "general_angiography": general_angiography,
    "general_robotic": general_robotic,
    "general_ophthalmic": general_ophthalmic,
    # POCUS procedure for focused cardiac ultrasound
    "pocus_cardiac": pocus_cardiac,
}

def get_procedure_config(procedure_type: str):
    """Get the procedure configuration module."""
    if procedure_type not in PROCEDURE_CONFIGS:
        available = ", ".join(PROCEDURE_CONFIGS.keys())
        raise ValueError(f"Unknown procedure type: {procedure_type}. Available: {available}")
    return PROCEDURE_CONFIGS[procedure_type]

def list_procedures() -> list[str]:
    """List available procedure types."""
    return list(PROCEDURE_CONFIGS.keys())
