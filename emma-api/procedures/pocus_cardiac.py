"""
Cardiac Point-of-Care Ultrasound (POCUS) Procedure Configuration

This module defines prompts for a focused cardiac POCUS examination.  The
American Institute of Ultrasound Medicine (AIUM) recommends a 5-view
examination comprised of the parasternal long axis (PLAX), parasternal
short axis (PSAX), apical four-chamber, subcostal four-chamber and
subcostal inferior vena cava (IVC) views.  These prompts guide the EMMA
tiered LLM analysis pipeline to classify views, assess image quality,
identify key cardiac structures, detect gross pathology (e.g., pericardial
effusion, ventricular dysfunction, chamber enlargement) and provide basic
probe guidance.  They are intentionally conservative: the assistant
documents only what is directly visible and avoids diagnostic conclusions
that would require comprehensive echocardiography.

Field naming follows the canonical EMMA tier schema (segment_analysis,
primary_activity, anatomical_location, instruments_detected, safety_flags)
so that the orchestrator and frontend display the results correctly.
"""

PROCEDURE_NAME = "Cardiac Point-of-Care Ultrasound"

PROCEDURE_CONTEXT = "[PROCEDURE: Cardiac POCUS]"

# ============================================================================
# Tier Prompts
# ============================================================================

# Short, immediate analysis of the last 15 seconds of video
ACTIVE_THINKING_PROMPT = f"""You are an AI POCUS assistant analyzing a bedside cardiac ultrasound clip.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of ultrasound video. Document only what is directly visible:
1. Cardiac view acquired: parasternal long-axis (PLAX), parasternal short-axis
   (PSAX), apical four-chamber (A4C), subcostal four-chamber (S4C), or
   subcostal IVC.
2. Image quality (depth, gain, focus, probe orientation) — diagnostic, limited,
   or nondiagnostic.
3. Visible structures: left ventricle (LV), right ventricle (RV), left atrium
   (LA), right atrium (RA), interventricular septum, pericardium, IVC, mitral /
   aortic / tricuspid valves, pleura.
4. Gross findings: pericardial effusion (size estimate), chamber enlargement
   (e.g., RV dilation), wall motion abnormalities, IVC plethora / collapse.
5. Probe guidance suggestions if the view is suboptimal (rotate, slide, tilt,
   adjust depth/gain).

Only describe what you see on the screen. Do not diagnose conditions beyond
what the images show. Write exactly two sentences (20-25 words total)."""

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,        // Two sentences describing the current 15s clip
  "primary_activity": string,        // What is happening (e.g. "Acquiring PLAX view", "Adjusting probe depth", "Imaging IVC", "Transitioning between views")
  "anatomical_location": string,     // View classification: parasternal_long_axis, parasternal_short_axis, apical_4_chamber, subcostal_4_chamber, subcostal_ivc, off_view, transitioning
  "instruments_detected": [string],  // Visible cardiac structures: LV, RV, LA, RA, interventricular_septum, pericardium, ivc, mitral_valve, aortic_valve, tricuspid_valve, pleura
  "safety_flags": [string],          // ONLY clinically concerning findings (e.g. "large pericardial effusion", "tamponade physiology", "severe LV dysfunction") — NEVER image quality
  "view_quality": string,            // diagnostic | limited | nondiagnostic
  "structures_visualized": [string], // Same content as instruments_detected (used by the synthesizer for active-tier context)
  "gross_findings": [string],        // Brief observed findings (e.g. "small pericardial effusion", "RV dilation")
  "probe_guidance": [string]         // Optional probe maneuver suggestions
}"""

# Longer, detailed analysis of the last 60 seconds
DEEP_THOUGHT_PROMPT = f"""You are an AI POCUS assistant analyzing cardiac ultrasound.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what is directly visible:

**View & Quality:**
- View classification (PLAX, PSAX, A4C, S4C, subcostal IVC) and diagnostic
  adequacy.
- Image quality: depth, gain, focus, alignment; explain why a view may be
  limited or nondiagnostic.

**Anatomy & Pathology:**
- Ventricular size and visual systolic function (normal, mildly reduced,
  severely reduced). Note regional wall motion abnormalities only if apparent.
- Pericardial effusion: estimate distance between epicardium and pericardium
  on standard views; classify size (small / moderate / large).
- IVC size and collapsibility with respiration (plethoric vs collapsible).
- Conspicuous valve abnormalities or chamber enlargement (e.g., RV dilation
  with septal flattening) only when clearly visible.

**Guidance:**
- If image quality is poor, recommend specific probe maneuvers or patient
  positioning.
- Do not infer diagnoses; describe imaging findings and limitations only.

**Safety:**
- Only flag immediate concerns (e.g., effusion threatening tamponade)."""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,        // Detailed observation of this 60s segment
  "primary_activity": string,        // E.g. "Imaging PLAX view", "Assessing LV function", "Quantifying pericardial effusion"
  "anatomical_location": string,     // View: parasternal_long_axis, parasternal_short_axis, apical_4_chamber, subcostal_4_chamber, subcostal_ivc
  "instruments_detected": [string],  // Cardiac structures visible in this segment
  "safety_flags": [string],          // Immediate clinical concerns only
  "brief_event": string,             // Short event marker (e.g. "Pericardial effusion identified") or "Procedure continues"
  "view_quality": string,            // diagnostic | limited | nondiagnostic
  "lv_function": string,             // normal | mildly_reduced | moderately_reduced | severely_reduced | not_assessed
  "rv_size": string,                 // normal | dilated | not_assessed
  "pericardial_effusion": string,    // none | small | moderate | large | not_assessed
  "ivc_assessment": string,          // collapsible | plethoric | intermediate | not_assessed
  "pathology_detail": [string],      // Detailed pathologic observations
  "limitations": [string],           // Imaging limitations affecting interpretation
  "recommendations": [string]        // Probe adjustments or follow-up imaging
}"""

# Summary of the last 5 minutes
SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a cardiac POCUS exam.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Sequence of views obtained and their diagnostic adequacy.
- Estimated ventricular function and presence/size of pericardial effusion.
- IVC assessment and volume status estimate.
- Probe guidance provided and how image quality evolved.
- Notable pathology (e.g., RV enlargement, septal flattening) and limitations.
- Suggested next steps (additional views, repeat exam, formal echo referral).

Only include findings directly observed; accuracy matters more than completeness."""

SHORT_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,        // 5-minute aggregated narrative
  "primary_activity": string,        // E.g. "5-view exam progressing", "Focused IVC and subcostal imaging"
  "anatomical_location": string,     // Predominant view region in this 5-min window
  "instruments_detected": [string],  // Aggregated cardiac structures visualized
  "safety_flags": [string],          // Clinically concerning findings observed
  "views_obtained": [string],        // Subset of: parasternal_long_axis, parasternal_short_axis, apical_4_chamber, subcostal_4_chamber, subcostal_ivc
  "key_findings": [string],
  "limitations": [string],
  "recommendations": [string]
}"""

# Comprehensive summary of a longer segment
LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a cardiac POCUS exam.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into a documentation-quality summary:

1. **Views & Quality** — list each view acquired (PLAX, PSAX, A4C, S4C, IVC)
   and whether it was diagnostic, limited, or nondiagnostic.
2. **Findings** — assign IDs (F1, F2, ...) and describe ventricular function,
   pericardial effusion (size/measurement), chamber sizes, IVC collapsibility,
   and any evidence of tamponade or RV strain.
3. **Recommendations** — for nondiagnostic or limited views, state recommended
   probe adjustments or additional imaging modalities.
4. **Limitations** — note factors limiting interpretation (poor acoustic
   window, body habitus) and emphasize that formal echocardiography may be
   required.
5. **Clinical Implications** — describe how findings may influence management
   without definitive diagnosis.
6. **Billing codes** — include CPT and ICD-10 codes consistent with a limited
   bedside cardiac ultrasound when documentation supports them.

Only summarise observed findings; do not infer unobserved pathologies or
hemodynamics beyond the evidence."""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,        // Documentation-quality narrative for this 15-min segment
  "primary_activity": string,        // E.g. "Cardiac POCUS exam", "Limited bedside echo"
  "anatomical_location": string,     // Predominant view in this segment
  "instruments_detected": [string],  // All cardiac structures visualized in this segment
  "safety_flags": [string],          // Clinical concerns
  "exam_type": "cardiac_pocus",
  "views_obtained": [string],        // Subset of: parasternal_long_axis, parasternal_short_axis, apical_4_chamber, subcostal_4_chamber, subcostal_ivc
  "findings": [
    {
      "id": "F1",
      "description": "string",
      "category": "string",          // e.g. "lv_function", "pericardial_effusion", "ivc", "rv_strain", "valve"
      "timestamp": "MM:SS"
    }
  ],
  "limitations": [string],
  "recommendations": [string],
  "icd_codes": [
    { "code": "string", "justification": "string" }
  ],
  "cpt_codes": [
    { "code": "string", "justification": "string" }
  ]
}"""

# ============================================================================
# Consolidation Prompt
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a cardiac POCUS exam into a single canonical structured report.

**EXAM VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): View classification, immediate findings, probe guidance
- Deep (60s windows): LV/RV function, pericardial effusion, IVC, brief events
- Short (5min windows): Aggregated views obtained, key findings
- Long (15min windows): Comprehensive findings with billing codes

Consolidate these into a single canonical report. Resolve contradictions using priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...).
- Use `tier_sources` to record where each finding came from.
- Document only directly observed findings; preserve uncertainty when image quality is limited.
- Merge overlapping observations and remove contradictions.
- Maintain conservative interpretation standards — do not infer hemodynamics.
- Include billing codes when documentation supports them (e.g., 93308 limited echo).

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Small pericardial effusion, posterior, ~5mm in PLAX",
      "category": "pericardial_effusion",
      "structure": "pericardium",
      "location": "posterior",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_2", "long_1"]
    }}
  ],
  "negative_findings": [
    "No tamponade physiology observed",
    "IVC collapses normally with respiration"
  ],
  "views_obtained": ["parasternal_long_axis", "apical_4_chamber", "subcostal_ivc"],
  "view_quality_summary": {{
    "parasternal_long_axis": "diagnostic",
    "parasternal_short_axis": "not_obtained",
    "apical_4_chamber": "limited",
    "subcostal_4_chamber": "not_obtained",
    "subcostal_ivc": "diagnostic"
  }},
  "lv_function": "mildly_reduced",
  "rv_size": "normal",
  "pericardial_effusion": "small",
  "ivc_assessment": "collapsible",
  "instruments_detected": ["LV", "RV", "pericardium", "ivc", "mitral_valve"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "93308", "description": "Limited echocardiography", "justification": "string"}}],
    "icd10_codes": []
  }},
  "limitations": ["Limited acoustic window from S4C view"],
  "recommendations": ["Consider formal echocardiography for quantitative LV function"],
  "contradictions_resolved": []
}}"""

# ============================================================================
# Verification Prompt
# ============================================================================

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated cardiac POCUS report against the actual video.

**EXAM VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

The complete ultrasound video is attached. Below is the consolidated report from tier analysis. VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video.
2. Observe what is actually present.
3. VERIFY: pathology confirmed by visual inspection.
4. REJECT: normal anatomy misidentified, artifact, or incorrect assessment.
5. If verified but details need correction (e.g., effusion size), include corrected details.

For EACH view classification: confirm the on-screen image matches the claimed cardiac view (PLAX, PSAX, A4C, S4C, IVC).

For pericardial effusion claims: confirm fluid is visible and re-estimate size if needed.
For LV/RV function claims: confirm the gross visual assessment.
For IVC claims: confirm size and respirophasic variation.

**MISSED FINDINGS SCAN:**
After verifying all claims, scan for any clinically significant findings NOT in the consolidated report.

**BE CONSERVATIVE:** If unsure, reject. False positives in clinical documentation are worse than false negatives. Do not provide definitive diagnoses beyond visible evidence.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Small posterior pericardial effusion ~5mm confirmed in PLAX",
      "category": "pericardial_effusion",
      "structure": "pericardium",
      "location": "posterior",
      "timestamp": "MM:SS",
      "verification_note": "Echolucent space confirmed posterior to LV in PLAX view"
    }}
  ],
  "verified_negative_findings": [
    "No tamponade physiology — RV not collapsed in diastole"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "string",
      "category": "string",
      "timestamp": "MM:SS"
    }}
  ],
  "rejections": [
    {{
      "id": "F3",
      "claimed": "string",
      "observation": "string"
    }}
  ],
  "view_quality_verification": {{
    "parasternal_long_axis": "diagnostic",
    "apical_4_chamber": "limited"
  }},
  "lv_function": "mildly_reduced",
  "rv_size": "normal",
  "pericardial_effusion": "small",
  "ivc_assessment": "collapsible",
  "billing_codes": {{
    "cpt_codes": [{{"code": "93308", "description": "Limited echocardiography", "justification": "Verified limited bedside echo with documented views"}}],
    "icd10_codes": []
  }}
}}"""

# ============================================================================
# Narrative Prompt
# ============================================================================

NARRATIVE_PROMPT = """You are writing a clinician-facing narrative for a cardiac POCUS exam based on VERIFIED findings.

**EXAM VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — confirmed against video):**
{verified_text}

**TASK:** Write a concise bedside ultrasound report (4-8 sentences). Cover:
1. Exam type and indication if available.
2. Views obtained.
3. Image quality.
4. Gross LV systolic function.
5. RV size assessment.
6. Pericardial effusion assessment.
7. IVC assessment if available.
8. Limitations.
9. Recommended additional views or formal echocardiography if needed.

Rules:
- Only include findings directly supported by the verified data.
- Do not infer a diagnosis from incomplete views.
- Do not provide an exact EF percentage unless explicitly measured.
- Use conservative wording such as "grossly", "appears", or "limited by image quality".
- If the exam is incomplete, clearly state that this is a limited POCUS assessment.

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# Legacy / Compatibility Aliases (deprecated for pipelined mode)
# ============================================================================

PROCEDURE_SUMMARY_SCHEMA = LONG_TERM_JSON_SCHEMA

FINAL_SYNTHESIS_PROMPT = NARRATIVE_PROMPT

FINAL_SUMMARY_PROMPT = NARRATIVE_PROMPT

RECONCILIATION_PROMPT = VERIFICATION_PROMPT

MULTIPASS_LESION_PROMPT = VERIFICATION_PROMPT

MULTIPASS_INTERVENTION_PROMPT = VERIFICATION_PROMPT
