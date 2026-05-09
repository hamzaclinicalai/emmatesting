"""
Cardiac Point-of-Care Ultrasound (POCUS) Procedure Configuration

This module defines prompts for a focused cardiac POCUS examination.  The
American Institute of Ultrasound Medicine (AIUM) recommends a 5‑view
examination comprised of the parasternal long axis (PLAX), parasternal
short axis (PSAX), apical four‑chamber, subcostal four‑chamber and
subcostal inferior vena cava (IVC) views【828750933659415†L262-L266】.  These
prompts guide a tiered large language model (LLM) analysis pipeline to
classify views, assess image quality, identify key cardiac structures,
detect gross pathology (e.g., pericardial effusion, ventricular
dysfunction, chamber enlargement) and provide basic probe guidance.  They
are intentionally conservative: the assistant documents only what is
directly visible and avoids diagnostic conclusions that would require
comprehensive echocardiography.

Key references:
 - AIUM practice parameters for point‑of‑care ultrasound examinations,
   which recommend a limited 5‑view cardiac exam【828750933659415†L262-L266】.
 - POCUS education materials describing measurement of pericardial
   effusions on standard views and classification by size【556915293263684†L188-L203】.
 - Evidence that IVC size and collapsibility can estimate volume status
   and guide fluid therapy, albeit with limitations【828750933659415†L323-L333】.

These prompts are designed for use with the EMMA video analysis pipeline
and follow the structure of other procedure modules.
"""

PROCEDURE_NAME = "Cardiac Point-of-Care Ultrasound"

PROCEDURE_CONTEXT = "[PROCEDURE: Cardiac POCUS]"

# ============================================================================
# Tier Prompts
# ============================================================================

# Short, immediate analysis of the last 15 seconds of video
ACTIVE_THINKING_PROMPT = f"""You are an AI POCUS assistant analyzing a bedside cardiac ultrasound clip.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of ultrasound video. Document:
1. Cardiac view acquired (parasternal long‑axis, parasternal short‑axis,
   apical four‑chamber, subcostal four‑chamber, subcostal IVC) as recommended
   for a 5‑view exam【828750933659415†L262-L266】.
2. Image quality factors (depth, gain, focus, probe orientation) and whether
   the view is diagnostic, limited or nondiagnostic.
3. Visible structures: left ventricle (LV), right ventricle (RV), left
   atrium (LA), right atrium (RA), interventricular septum, pericardium,
   IVC, valves, pleura.
4. Gross findings: pericardial effusion (estimate size), chamber enlargement
   (e.g., RV dilation), obvious wall motion abnormalities, IVC collapsibility.
5. Probe guidance suggestions to optimize the view (e.g., rotate, slide,
   adjust depth or gain).

Note: Only describe what you see on the screen. Do not diagnose conditions
beyond what the images show. Do not infer hemodynamics; describe
observations qualitatively. Write exactly two sentences (20‑25 words
total)."""

# Longer, detailed analysis of the last 60 seconds
DEEP_THOUGHT_PROMPT = f"""You are an AI POCUS assistant analyzing cardiac ultrasound.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what is visible:

**View & Quality:**
- View classification (PLAX, PSAX, apical four‑chamber, subcostal four‑chamber,
  subcostal IVC) and diagnostic adequacy based on the 5‑view exam【828750933659415†L262-L266】.
- Image quality: assess depth, gain, focus and alignment; explain why a view
  may be limited or nondiagnostic.

**Anatomy & Pathology:**
- Describe ventricular size and systolic function (normal, mildly reduced,
  severely reduced) using visual assessment. Note regional wall motion
  abnormalities if apparent.
- Identify pericardial effusion; measure the distance between epicardium and
  pericardium on standard views and classify effusion size (small,
  moderate, large)【556915293263684†L188-L203】.
- Assess IVC size and collapsibility with respiration to estimate volume
  status (plethoric vs collapsible)【828750933659415†L323-L333】.
- Comment on valve morphology if conspicuously abnormal or on chamber
  enlargement (e.g., RV dilation with septal flattening).

**Guidance:**
- If image quality is poor, recommend specific probe maneuvers (slide, tilt,
  rotate) or patient positioning to improve it.
- Do not infer diagnoses; only describe imaging findings and limitations.

**Safety:**
- Note scanning artifacts or poor acoustic windows but do not assign
  safety flags unless there is an immediate concern (e.g., significant
  effusion threatening tamponade).

Only document completed image acquisitions; do not speculate about
unobserved structures."""

# Summary of the last 5 minutes
SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a cardiac POCUS exam.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Sequence of views obtained and their diagnostic adequacy.
- Estimated ventricular function and presence/size of pericardial effusion
  measured on standard views【556915293263684†L188-L203】.
- IVC assessment and volume status estimates【828750933659415†L323-L333】.
- Probe guidance provided and how image quality evolved.
- Notable pathologies (e.g., RV enlargement, septal flattening) and
  limitations impacting interpretation.
- Suggested next steps (obtain additional views, repeat exam, refer for
  formal echocardiography).

Only include findings directly observed; accuracy matters more than
completeness."""

# Comprehensive summary of a longer segment
LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a cardiac POCUS exam.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into a documentation‑quality summary:

1. **Views & Quality** — list each view acquired (PLAX, PSAX, apical four‑chamber,
   subcostal four‑chamber, IVC) and whether it was diagnostic, limited or
   nondiagnostic.
2. **Findings** — assign IDs (F1, F2) and describe ventricular function,
   pericardial effusion (size/measurement)【556915293263684†L188-L203】, chamber sizes,
   IVC collapsibility and any evidence of tamponade or RV strain【828750933659415†L323-L333】.
3. **Recommendations** — for nondiagnostic or limited views, state
   recommended probe adjustments or additional imaging modalities.
4. **Limitations** — note factors limiting interpretation (e.g., poor
   acoustic window, obesity) and emphasise that formal echocardiography may
   be required.
5. **Clinical Implications** — describe how findings may influence management
   (e.g., suspicion of tamponade, fluid responsiveness, reduced LVEF) but
   avoid definitive diagnosis.

Only summarise observed findings; do not infer unobserved pathologies or
hemodynamics beyond the evidence."""

# Final synthesis for complete exam
FINAL_SYNTHESIS_PROMPT = """You are generating the final report from a cardiac POCUS examination.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete ultrasound exam is attached. Supporting observations are provided below.

--- SUPPORTING OBSERVATIONS ---
{observation_context}
--- END OBSERVATIONS ---

**Instructions:**
1. Review the entire exam and create a cohesive summary.
2. Use the observations as context to ensure completeness.
3. Document the sequence of views obtained, image quality, and key findings.

**Accuracy requirements:**
- Only describe findings visible in the exam.
- Do not infer hemodynamic parameters or diagnoses not supported by images.
- Note limitations and recommend follow‑up if needed.

**Report structure (JSON):**

1. **exam_summary**: Narrative describing views obtained, image quality, and key observations.
2. **views** array: each entry includes view_type (PLAX, PSAX, apical four‑chamber, subcostal, IVC), diagnostic_quality (diagnostic/limited/nondiagnostic), and timestamps.
3. **findings** array: each entry includes id, description of ventricular function, effusion size, IVC assessment, chamber sizes, and evidence of tamponade or RV strain.
4. **recommendations**: suggestions for additional imaging or follow‑up.
"""

# ============================================================================
# Consolidation Prompt
# ============================================================================

CONSOLIDATION_PROMPT = """
You are consolidating multiple cardiac POCUS observations into a single coherent summary.

Tasks:
1. Merge overlapping findings.
2. Remove contradictory statements unless uncertainty is important.
3. Prioritize directly visualized anatomy and findings.
4. Maintain conservative interpretation standards.
5. Preserve uncertainty when image quality is limited.

Focus on:
- Cardiac view classification
- Image quality
- LV systolic function
- RV size
- Pericardial effusion
- IVC assessment
- Probe guidance recommendations
- Limitations

Do not infer diagnoses beyond visible findings.
Return a concise structured clinical summary.
"""

# ============================================================================
# Verification Prompt
# ============================================================================

VERIFICATION_PROMPT = """
You are verifying the accuracy and consistency of a cardiac POCUS interpretation.

Tasks:
1. Ensure all findings are directly supported by the ultrasound images.
2. Remove unsupported conclusions or speculative diagnoses.
3. Confirm that view classifications are correct.
4. Ensure image quality limitations are acknowledged.
5. Verify consistency between anatomy descriptions and findings.
6. Preserve uncertainty where appropriate.

Specifically verify:
- Apical 4 chamber identification
- LV/RV visualization
- Pericardial effusion assessment
- Gross systolic function statements
- IVC observations if present
- Probe guidance recommendations

Do not overstate findings.
Do not provide definitive diagnoses beyond visible evidence.

Return a corrected and internally consistent summary.
"""

# ============================================================================
# JSON Schemas
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,        // Two sentences (20-25 words) describing what is currently visible on the ultrasound
  "primary_activity": string,        // What is happening (view acquisition, probe optimization, measurement, etc.)
  "anatomical_location": string,     // Cardiac structure focus (LV, RV, LA, RA, valves, pericardium, IVC)
  "view": string,                    // PLAX, PSAX, apical_4C, subcostal_4C, subcostal_IVC, or indeterminate
  "view_quality": string,            // diagnostic, limited, nondiagnostic
  "anatomy_identified": [string],    // Visible structures
  "findings": [string],              // Observed findings (effusion, chamber dilation, wall motion, IVC collapsibility)
  "limitations": [string],           // Image quality factors limiting interpretation
  "instruments_detected": [string],  // Ultrasound probe type if identifiable (e.g., phased_array)
  "safety_flags": [string]           // ONLY clinical concerns (e.g., suspected tamponade) — NEVER image artifacts
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,        // Detailed observation of this 60-second segment
  "primary_activity": string,        // Key activities observed (views acquired, optimizations, measurements)
  "anatomical_location": string,     // Cardiac structures examined
  "instruments_detected": [string],  // Probe(s) used if identifiable
  "safety_flags": [string],          // ONLY clinical concerns
  "brief_event": string,             // 3-5 word summary of key event (only if a notable view/finding completed)
  "view": string,                    // PLAX, PSAX, apical_4C, subcostal_4C, subcostal_IVC, or mixed
  "view_quality": string,            // diagnostic, limited, nondiagnostic
  "lv_function": string,             // normal, mildly_reduced, moderately_reduced, severely_reduced, indeterminate
  "rv_size": string,                 // normal, dilated, indeterminate
  "pericardial_effusion": string,    // none, small, moderate, large, indeterminate (with measurement if visible)
  "ivc_assessment": string,          // collapsible, plethoric, indeterminate (with size if visible)
  "findings": [string],              // Observed findings
  "limitations": [string],           // Image quality limitations
  "recommendations": [string]        // Probe maneuvers or additional views to obtain
}"""

SHORT_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,        // Synthesized summary of 5-minute segment
  "primary_activity": string,        // Key activities across this window
  "anatomical_location": string,     // Cardiac regions covered
  "instruments_detected": [string],  // Probes/equipment observed
  "safety_flags": [string],          // ONLY clinical concerns
  "views_obtained": [string],        // Views acquired in this window
  "key_findings": [string],          // Notable findings
  "limitations": [string],
  "recommendations": [string]
}"""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,        // Comprehensive segment summary
  "primary_activity": string,        // Key activities
  "anatomical_location": string,     // Cardiac regions covered
  "instruments_detected": [string],
  "safety_flags": [string],          // ONLY clinical concerns (e.g., tamponade physiology, severe RV strain)
  "exam_type": "cardiac_pocus",
  "views_obtained": [string],        // PLAX, PSAX, apical_4C, subcostal_4C, subcostal_IVC
  "findings": [string],
  "limitations": [string],
  "recommendations": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Narrative Prompt
# ============================================================================

NARRATIVE_PROMPT = """
You are generating the final clinician-facing narrative for a cardiac POCUS examination.

Use the verified structured findings to write a concise bedside ultrasound report.

Include:
1. Exam type and indication if available.
2. Views obtained.
3. Image quality.
4. Key visible anatomy.
5. Gross LV systolic function.
6. RV size assessment.
7. Pericardial effusion assessment.
8. IVC assessment if available.
9. Limitations.
10. Recommended additional views or formal echocardiography if needed.

Rules:
- Only include findings directly supported by the ultrasound video.
- Do not infer a diagnosis from incomplete views.
- Do not provide exact EF percentage unless explicitly measured.
- Use conservative wording such as “grossly,” “appears,” or “limited by image quality.”
- If the exam is incomplete, clearly state that this is a limited POCUS assessment.

Return a polished clinical narrative suitable for a POCUS report.
"""

# ============================================================================
# Legacy / Compatibility Aliases
# ============================================================================

PROCEDURE_SUMMARY_SCHEMA = LONG_TERM_JSON_SCHEMA

FINAL_SUMMARY_PROMPT = FINAL_SYNTHESIS_PROMPT

RECONCILIATION_PROMPT = VERIFICATION_PROMPT

MULTIPASS_LESION_PROMPT = VERIFICATION_PROMPT

MULTIPASS_INTERVENTION_PROMPT = VERIFICATION_PROMPT