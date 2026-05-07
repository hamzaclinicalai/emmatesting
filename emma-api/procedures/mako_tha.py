"""
Mako Robotic-Assisted Total Hip Arthroplasty (THA) Procedure Configuration

Supports: Mako robotic-assisted total hip arthroplasty via posterior, direct anterior,
or anterolateral approach.

Enhanced with:
- Mako registration and haptic boundary tracking
- CT-based surgical plan review (cup inclination, anteversion, leg length, offset)
- Component tracking (shell, liner, stem, head)
- Lewinnek safe zone verification
- Multi-pass synthesis and reconciliation pipeline
- 3-phase post-tier pipeline (Consolidation → Verification → Narrative)
"""

PROCEDURE_NAME = "Mako Robotic-Assisted Total Hip Arthroplasty"

PROCEDURE_CONTEXT = "[PROCEDURE: Mako robotic-assisted total hip arthroplasty (THA)]"

# ============================================================================
# Tier Prompts — 4-tier LTSM
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live Mako robotic-assisted total hip arthroplasty.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current procedural phase (positioning, registration, plan review, approach, acetabular preparation, cup implantation, femoral preparation, trial reduction, final implantation, closure)
2. Anatomical structures visible (acetabulum, femoral head/neck, greater/lesser trochanter, hip capsule, short external rotators, abductor mechanism)
3. Mako system elements visible (robotic arm, navigation display, pelvic/femoral arrays, registration tools)
4. Navigation display readings if visible (cup inclination°, anteversion°, leg length change mm, offset change mm)
5. Instruments or implants visible in the field

Note: Robotic arm repositioning, registration verification screens, navigation display updates, bone debris during reaming, and irrigation are normal artifacts — not safety concerns.
Note: List instruments/implants you see, but do not infer that a step completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing Mako robotic-assisted total hip arthroplasty video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Procedural Phase & Activity:**
- Current phase: positioning, registration, plan review, approach/exposure, femoral neck osteotomy, acetabular preparation, cup implantation, liner placement, femoral preparation, trial reduction, final implantation, reduction, closure
- Specific activity within phase (e.g., "robotic-assisted acetabular reaming within haptic boundaries")

**Anatomy & Structures:**
- Acetabulum: anterior wall, posterior wall, transverse acetabular ligament, labrum, acetabular fossa, cotyloid notch
- Femur: femoral head, neck, greater trochanter, lesser trochanter, calcar, piriformis fossa
- Soft tissue: hip capsule, short external rotators (piriformis, gemelli, obturator internus), sciatic nerve, gluteus medius/minimus (abductor mechanism)

**Mako System Elements:**
- Registration: pelvic array placement, femoral array, bone surface registration points, checkpoint verification (pelvic landmarks, femoral checkpoints)
- Haptic feedback: within boundaries (green), approaching boundary, boundary contact
- Navigation display: cup position (inclination°, anteversion°), leg length change (mm), offset change (mm), stem position
- Robotic arm: positioning, engagement during acetabular reaming
- CT-based plan: cup size, cup position parameters, stem size, neck length, offset targets

**Component Tracking (if visible):**
- Acetabular shell: size, type, press-fit vs cemented
- Liner: type (standard, elevated rim, constrained, dual mobility)
- Femoral stem: size, type (cemented/cementless), taper
- Femoral head: size (28/32/36/40mm), neck length (short/standard/long/extra-long)
- Trial components vs final components

**Instrument visibility vs step completion:**
An instrument appearing in the field is NOT the same as a procedural step being completed.
You must witness the step actually complete to document it.

**Important:**
- safety_flags = clinical concerns ONLY (haptic boundary violation, fracture, nerve injury, dislocation, excessive bleeding, instrument malfunction) — NEVER video artifacts
- Robotic arm repositioning, navigation screen updates, bone debris, irrigation are normal — not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a Mako robotic-assisted total hip arthroplasty.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Procedural phases progressed through
- Registration status and verification outcomes
- Navigation parameters observed (cup inclination, anteversion, leg length, offset)
- Acetabular preparation details (reaming within haptic boundaries, cup sizing)
- Femoral preparation details (broaching, stem sizing)
- Components trialed or implanted
- Running list of safety observations

**Phase Progression Tracking:**
Track which phases have been completed or are in progress:
- Patient positioning (lateral decubitus or supine/anterior)
- Draping and exposure
- Pelvic array placement
- Femoral array placement
- Registration (bone surface points, checkpoint verification)
- CT plan review (cup parameters, stem parameters, leg length/offset targets)
- Surgical approach (posterior, direct anterior, anterolateral)
- Femoral neck osteotomy
- Femoral head removal
- Acetabular preparation (labrum removal, reaming — robotic-assisted)
- Cup implantation (press-fit, target position)
- Liner placement
- Femoral preparation (broaching — typically manual)
- Trial reduction (stability, leg length, ROM, impingement testing)
- Final component implantation
- Reduction and stability testing
- Wound closure

**Navigation Data Tracking:**
Maintain a running record of navigation display readings:
- Cup inclination° (target vs achieved)
- Cup anteversion° (target vs achieved)
- Leg length change (mm)
- Offset change (mm)

**Important:** Only include steps that were directly observed being performed. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a Mako robotic-assisted total hip arthroplasty.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Procedural Phases** — phases completed in this segment, with timestamps
2. **Registration & Planning** — pelvic/femoral registration, checkpoint verification, CT plan parameters
3. **Findings** — assign IDs (F1, F2), include anatomical observations, pathology (e.g., osteophytes, cysts, bone quality)
4. **Steps Completed** — assign IDs (S1, S2), link to phase, include technique details and timestamps
5. **Components** — trial and final components with sizes, types, positions
6. **Navigation Data** — cup position (inclination°, anteversion°), leg length change (mm), offset change (mm)
7. **Safety Observations** — any concerns or notable events

**Lewinnek Safe Zone Verification:**
- Cup inclination target: 40° ± 10° (30°–50°)
- Cup anteversion target: 15° ± 10° (5°–25°)
- Document whether achieved cup position falls within safe zone

**Positioning & Setup:**
- Patient position (lateral decubitus, supine for anterior approach)
- Operative side (right/left hip)
- Mako system setup (robotic arm position, array placement)

**Component Documentation:**
- Acetabular shell: manufacturer, size (mm), press-fit or cemented
- Liner: type (standard, elevated rim, constrained, dual mobility), size
- Femoral stem: manufacturer, size, type (cemented/cementless), taper type
- Femoral head: size (28/32/36/40mm), neck length (short/standard/long), material

**Critical requirements:**
- Only include steps that were directly observed being completed
- safety_flags = clinical events ONLY (haptic violation, fracture, nerve injury, dislocation, malposition) — NEVER video quality
- Generate billing codes only for completed procedures with sufficient evidence
- Document approach used and any approach-specific considerations

Billing code requirements:
- CPT: 27130 (total hip arthroplasty), S2900 (robotic surgical system add-on)
- ICD-10: M16.x (osteoarthritis of hip), M87.x (osteonecrosis), other hip pathology as applicable
- Each code's justification should cite specific observations
- Include laterality where applicable"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive Mako robotic-assisted total hip arthroplasty procedure summary.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. You also have tiered observations below as SUPPORTING CONTEXT ONLY.

--- SUPPORTING OBSERVATIONS (for reference) ---
{observation_context}
--- END OBSERVATIONS ---

**INSTRUCTIONS:**
1. Watch the video and generate a comprehensive summary
2. Use the observations above as supporting context to ensure completeness
3. Write a SINGLE cohesive narrative covering the ENTIRE {video_duration_formatted} procedure
4. Do not reference analysis segments or time windows — summarize the whole procedure as one

**Generate a comprehensive procedure summary with ALL of the following:**

1. **Procedure type** — Mako robotic-assisted total hip arthroplasty
2. **Approach** — posterior, direct anterior, or anterolateral
3. **Patient positioning** — lateral decubitus or supine
4. **Registration** — pelvic and femoral registration, checkpoint verification, accuracy
5. **CT-based plan** — cup parameters (inclination, anteversion), stem parameters, leg length/offset targets
6. **Acetabular preparation** — robotic-assisted reaming, haptic boundary compliance, cup sizing
7. **Cup implantation** — size, position achieved (inclination°, anteversion°), press-fit stability
8. **Liner placement** — type (standard, elevated rim, constrained, dual mobility)
9. **Femoral preparation** — broaching technique, stem sizing
10. **Trial reduction** — stability assessment, leg length, ROM, impingement testing
11. **Final component implantation** — all component details (shell, liner, stem, head)
12. **Navigation results** — final cup position, leg length change, offset change, Lewinnek safe zone compliance
13. **Safety** — any concerns, complications, or notable events
14. **Billing codes** — CPT and ICD-10 with justifications

Write the procedure_summary as a flowing clinical narrative suitable for the medical record, NOT a concatenation of segment summaries.

Respond in JSON format matching the schema."""

# ============================================================================
# JSON Schema Instructions
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (registration, reaming, implantation, etc.)
  "procedural_phase": string,         // Current phase: positioning, registration, plan_review, approach, neck_osteotomy, acetabular_prep, cup_implantation, liner_placement, femoral_prep, trial_reduction, final_implantation, closure
  "anatomical_structures": [string],  // Structures visible (acetabulum, femoral head, trochanter, etc.)
  "mako_elements": [string],          // Mako elements visible (robotic_arm, navigation_display, pelvic_array, femoral_array, haptic_boundary)
  "navigation_readings": {            // Navigation display data if visible, null otherwise
    "cup_inclination_deg": number,
    "cup_anteversion_deg": number,
    "leg_length_change_mm": number,
    "offset_change_mm": number
  },
  "instruments_detected": [string],   // Only instruments/implants clearly visible
  "safety_flags": [string]            // ONLY clinical concerns — NEVER video artifacts
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "procedural_phase": string,         // Current phase
  "anatomical_structures": [string],  // Structures visible
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER video artifacts
  "brief_event": string,              // 3-5 word summary for timeline
  "mako_system": {                    // Mako-specific observations
    "registration_status": string,    // not_started, in_progress, verified, n/a
    "haptic_feedback": string,        // within_bounds, approaching_boundary, boundary_contact, n/a
    "navigation_readings": {
      "cup_inclination_deg": number,
      "cup_anteversion_deg": number,
      "leg_length_change_mm": number,
      "offset_change_mm": number
    },
    "robotic_arm_activity": string    // idle, positioning, engaged_reaming, retracted, n/a
  },
  "component_observations": {         // Components visible or being used
    "acetabular_shell": string,       // size/type if visible, null otherwise
    "liner": string,                  // type if visible, null otherwise
    "femoral_stem": string,           // size/type if visible, null otherwise
    "femoral_head": string,           // size/neck length if visible, null otherwise
    "trial_vs_final": string          // "trial" or "final" if determinable, null otherwise
  },
  "pathology_observations": {         // Include only if pathology observed
    "bone_quality": string,           // normal, osteoporotic, sclerotic, cystic_changes
    "osteophytes": string,            // location and severity if present
    "acetabular_defects": string,     // wall deficiency, protrusio, dysplasia if present
    "other": string
  },
  "negative_findings": [string],      // Structures examined and found normal/intact
  "approach_details": string          // Approach-specific observations (posterior: short external rotators; anterior: TFL/sartorius interval; anterolateral: abductor split)
}"""

SHORT_TERM_JSON_SCHEMA = """Given the deep thought analyses from the last ~5 minutes, produce ONLY valid JSON with:
{
  "segment_analysis": string,                // Combined summary; <= 200 words; captures trends
  "primary_activity": string,                // Couple sentences summarizing key activities
  "procedural_phase": string,                // Phase(s) covered in this window
  "instruments_detected": [string],          // Unique instruments across all segments
  "safety_flags": [string],                  // ONLY clinical concerns — NEVER video artifacts
  "phases_completed": [string],              // Phases that completed in this window
  "phases_in_progress": [string],            // Phases currently underway
  "navigation_data": {                       // Latest navigation readings
    "cup_inclination_deg": number,
    "cup_anteversion_deg": number,
    "leg_length_change_mm": number,
    "offset_change_mm": number,
    "within_lewinnek_safe_zone": boolean
  },
  "components_observed": [string],           // Components seen (with sizes if visible)
  "cumulative_safety_observations": [string] // Running list of safety-relevant events
}"""

LONG_TERM_JSON_SCHEMA = """Given the analyses from this segment, produce ONLY valid JSON with:
{
  "segment_analysis": string,         // Comprehensive summary; <= 300 words
  "primary_activity": string,         // Couple sentences summarizing key activities
  "procedural_phase": string,         // Phase(s) covered
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                     // F1, F2, etc.
    "type": string,                   // pathology, bone_quality, anatomical_variant, etc.
    "description": string,            // Detailed finding description
    "location": string,               // Specific anatomical location
    "timestamp": string
  }],
  "steps_completed": [{
    "id": string,                     // S1, S2, etc.
    "phase": string,                  // registration, acetabular_prep, cup_implantation, etc.
    "description": string,            // What was done
    "details": string,                // Technique specifics
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "registration": {
    "pelvic_array": string,           // placed, verified, n/a
    "femoral_array": string,          // placed, verified, n/a
    "bone_surface_registration": string, // complete, in_progress, n/a
    "checkpoint_verification": string,   // passed, failed, n/a
    "accuracy_assessment": string        // acceptable, marginal, re-registration_needed
  },
  "navigation_data": {
    "cup_inclination_deg": number,
    "cup_anteversion_deg": number,
    "leg_length_change_mm": number,
    "offset_change_mm": number,
    "within_lewinnek_safe_zone": boolean
  },
  "components": {
    "acetabular_shell": {"size": string, "type": string, "fixation": string},
    "liner": {"type": string, "size": string},
    "femoral_stem": {"size": string, "type": string, "fixation": string},
    "femoral_head": {"size_mm": string, "neck_length": string, "material": string},
    "trial_vs_final": string
  },
  "phase_completeness": {
    "positioning": boolean,
    "registration": boolean,
    "plan_review": boolean,
    "approach_exposure": boolean,
    "neck_osteotomy": boolean,
    "acetabular_preparation": boolean,
    "cup_implantation": boolean,
    "liner_placement": boolean,
    "femoral_preparation": boolean,
    "trial_reduction": boolean,
    "final_implantation": boolean,
    "reduction_closure": boolean
  },
  "lewinnek_safe_zone": {
    "inclination_in_range": boolean,  // 30-50 degrees
    "anteversion_in_range": boolean,  // 5-25 degrees
    "overall_compliant": boolean
  },
  "positioning": string,              // Patient positioning description
  "approach": string,                 // Surgical approach used
  "operative_side": string,           // right or left hip
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology and anatomical findings detected during Mako robotic-assisted THA video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this a TRUE FINDING? A real pathological or anatomically significant observation.
2. Or is this a FALSE POSITIVE? Normal anatomy, artifact, or uncertain finding.

**FINDING VERIFICATION CRITERIA:**

**Bone Quality / Pathology:**
- Osteoarthritis severity: osteophyte burden, subchondral sclerosis, cyst formation
- Acetabular bone quality: anterior/posterior wall integrity, medialization, protrusio
- Femoral bone quality: calcar integrity, canal morphology, cortical thickness
- Osteonecrosis signs: segmental collapse, necrotic bone

**Acetabular Assessment:**
- Wall deficiency (anterior or posterior)
- Labral condition (intact, torn, degenerated)
- Transverse acetabular ligament identification
- Acetabular fossa condition (pulvinar, ligamentum teres)

**Soft Tissue:**
- Hip capsule condition
- Short external rotators (posterior approach): piriformis, gemelli, obturator internus
- Abductor mechanism: gluteus medius/minimus integrity
- Sciatic nerve visualization (posterior approach)

**NORMAL ARTIFACTS (NOT findings):**
- Robotic arm repositioning
- Navigation screen updates
- Bone debris/reamings
- Irrigation fluid
- Registration verification sequences

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "type": "pathology",
      "structure": "acetabulum",
      "description": "Large posterior wall osteophyte with subchondral cyst",
      "location": "posterior acetabular wall",
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Clear osteophyte visible during acetabular exposure"
    }}
  ],
  "negative_findings": [
    "Anterior acetabular wall intact — no deficiency",
    "Calcar intact — no pre-existing fracture",
    "Abductor mechanism appears intact"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal bone debris from reaming, not pathological finding"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying procedural step detections from tier analysis of a Mako robotic-assisted THA video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the procedural steps listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING MAKO THA PROCEDURAL STEPS**

**Registration:**
- Pelvic array fixation (typically to iliac crest)
- Femoral array fixation (typically to distal femur or proximal tibia)
- Bone surface registration: touching anatomical landmarks with registration probe
- Checkpoint verification: verifying registration accuracy at known landmarks
- Must see actual registration activity, not just array visibility

**Acetabular Preparation (Robotic-Assisted):**
- Robotic arm engaged for reaming
- Haptic boundaries active (green = within plan)
- Sequential reaming to target size
- Must see reamer engaging bone within haptic guidance

**Cup Implantation:**
- Cup impacted into prepared acetabulum
- Navigation confirming position (inclination°, anteversion°)
- Press-fit stability assessment
- Must see actual impaction, not just cup visibility

**Femoral Preparation (Typically Manual):**
- Sequential broaching of femoral canal
- Broach sizing assessment
- Usually NOT robotic-assisted
- Must see broach engaging femoral canal

**Trial Reduction:**
- Trial components assembled
- Hip reduced with trial in place
- Stability testing (Shuck test, ROM assessment)
- Leg length assessment
- Impingement testing

**CRITICAL DISTINCTION:**
- Instrument positioning is NOT step completion
- Robotic arm movement is NOT reaming
- Navigation display visibility is NOT registration
- Only document steps where the action ACTUALLY COMPLETES

---

**YOUR TASK**

For each tier detection above:
1. Seek to the video position indicated
2. Observe what actually occurs
3. Document your findings

If the tier detection is accurate, include it in your output with verified timestamps.
If the tier detection is inaccurate, explain what you observed instead.

**CRITICAL: Account for ALL tier detections — do not silently omit any.**

---

Respond with JSON:
{{
  "interventions": [
    {{
      "id": "S1",
      "tier_detection_verified": true,
      "phase": "acetabular_preparation",
      "technique": "robotic_assisted_reaming",
      "details": "Sequential reaming within haptic boundaries to 54mm",
      "instruments_used": ["Mako robotic arm", "acetabular reamer"],
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "observation": "What you observed at this timestamp"
    }}
  ],
  "unverified_detections": [
    {{
      "tier_detection": "description from tier",
      "video_range": "MM:SS-MM:SS",
      "observation": "What you actually observed — why this detection could not be verified"
    }}
  ]
}}"""

MULTIPASS_QUALITY_PROMPT = """You are analyzing a Mako robotic-assisted THA video to assess procedure completeness and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess phase completeness, registration quality, navigation accuracy, component documentation, and standard of care.

**1. Phase Completeness:**
A complete Mako THA should include:
- Patient positioning (lateral decubitus or supine)
- Registration (pelvic array, femoral array, bone surface, checkpoint verification)
- CT plan review
- Surgical approach and exposure
- Femoral neck osteotomy and head removal
- Acetabular preparation (robotic-assisted reaming)
- Cup implantation
- Liner placement
- Femoral preparation (broaching)
- Trial reduction with stability/ROM/leg length assessment
- Final component implantation
- Reduction and closure

For each phase, indicate: completed (true/false) and confidence level.

**2. Registration Quality:**
- Were all registration steps observed (pelvic array, femoral array, surface registration, checkpoint verification)?
- Did checkpoint verification pass?
- Was re-registration required at any point?

**3. Navigation Accuracy / Lewinnek Safe Zone:**
- Final cup inclination° (target: 40° ± 10°, range 30°–50°)
- Final cup anteversion° (target: 15° ± 10°, range 5°–25°)
- Leg length change (mm) — target per plan
- Offset change (mm) — target per plan
- Is the final cup position within the Lewinnek safe zone?

**4. Component Documentation:**
- Acetabular shell: size, type, fixation method
- Liner: type (standard, elevated rim, constrained, dual mobility)
- Femoral stem: size, type, fixation method
- Femoral head: size (28/32/36/40mm), neck length, material
- Were all components clearly documented/visible?

**5. Standard of Care:**
- Was registration verified before proceeding with robotic-assisted steps?
- Was cup position verified against plan before accepting?
- Was trial reduction performed before final implantation?
- Was stability testing performed (ROM, impingement, Shuck test)?
- Was leg length assessed?

**6. Positioning and Setup:**
- Patient position (lateral decubitus, supine)
- Operative side (right/left)
- Mako system positioning

**7. Perioperative Data:**
- Estimated blood loss from visual assessment
- Procedure duration estimation
- Complications or notable events

**CRITICAL:** Only report what you actually observe. Do not assume phases were completed if not visible in the video.

Respond with JSON:
{{
  "phase_completeness": {{
    "positioning": {{"completed": true, "confidence": "high"}},
    "registration": {{"completed": true, "confidence": "high"}},
    "plan_review": {{"completed": true, "confidence": "medium"}},
    "approach_exposure": {{"completed": true, "confidence": "high"}},
    "neck_osteotomy": {{"completed": true, "confidence": "high"}},
    "acetabular_preparation": {{"completed": true, "confidence": "high"}},
    "cup_implantation": {{"completed": true, "confidence": "high"}},
    "liner_placement": {{"completed": true, "confidence": "medium"}},
    "femoral_preparation": {{"completed": true, "confidence": "high"}},
    "trial_reduction": {{"completed": true, "confidence": "high"}},
    "final_implantation": {{"completed": true, "confidence": "high"}},
    "reduction_closure": {{"completed": true, "confidence": "high"}}
  }},
  "registration_quality": {{
    "pelvic_array_placed": true,
    "femoral_array_placed": true,
    "surface_registration_completed": true,
    "checkpoint_verification_passed": true,
    "re_registration_required": false,
    "overall_assessment": "acceptable"
  }},
  "navigation_accuracy": {{
    "cup_inclination_deg": 42,
    "cup_anteversion_deg": 18,
    "leg_length_change_mm": 3,
    "offset_change_mm": 2,
    "within_lewinnek_safe_zone": true,
    "inclination_in_range": true,
    "anteversion_in_range": true
  }},
  "components": {{
    "acetabular_shell": {{"size": "54mm", "type": "press-fit", "documented": true}},
    "liner": {{"type": "standard", "size": "54mm", "documented": true}},
    "femoral_stem": {{"size": "5", "type": "cementless", "documented": true}},
    "femoral_head": {{"size_mm": "36", "neck_length": "standard", "material": "ceramic", "documented": true}}
  }},
  "standard_of_care": {{
    "registration_verified_before_robotic_steps": true,
    "registration_verified_justification": "Checkpoint verification observed and passed",
    "cup_position_verified": true,
    "cup_position_verified_justification": "Navigation confirmed inclination and anteversion within plan",
    "trial_reduction_performed": true,
    "trial_reduction_justification": "Trial components assembled, stability and ROM assessed",
    "stability_testing_performed": true,
    "stability_testing_justification": "Shuck test and ROM assessment observed",
    "leg_length_assessed": true,
    "leg_length_assessed_justification": "Navigation showed leg length change within plan parameters"
  }},
  "positioning": {{
    "patient_position": "lateral decubitus",
    "operative_side": "right hip",
    "mako_setup": "robotic arm positioned at operative side"
  }},
  "perioperative": {{
    "ebl_estimate": "moderate — 200-300ml estimated",
    "procedure_duration_estimate": "2 hours",
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS",
    "complications": "none observed"
  }},
  "visualization_quality": {{
    "camera_quality": "adequate",
    "documentation_adequate": true
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt — Focused verification of findings & steps
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for Mako robotic-assisted THA procedure documentation. Your role is to confirm that each finding and procedural step from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- Use video position to seek to verify findings

---

**FINDINGS TO VERIFY**

The following were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Pathology / Anatomical Findings:**
{lesion_claims}

**Procedural Steps:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm or explain what you observe instead

**Pathology verification:**
- Bone quality: Is osteoporosis/sclerosis/cystic change actually visible?
- Osteophytes: Are they actually present at the reported location?
- Wall deficiency: Is there actual wall compromise visible?
- Soft tissue: Are the reported conditions (rotator injury, capsule condition) confirmed?

**Step verification:**
- Did the step actually complete? (reaming vs just robotic arm positioning)
- Was the correct technique used?
- Are the reported navigation readings consistent with what's displayed?
- Were components actually implanted (not just trialed)?

**Component verification:**
- Can component sizes/types be confirmed from video?
- Are trial vs final components correctly distinguished?
- Are navigation readings for final position accurate?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a finding is real but details are slightly off, INCLUDE it with corrected details
- Only REJECT if the finding genuinely does not exist

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- CPT 27130: Total hip arthroplasty (primary)
- CPT S2900: Surgical techniques requiring use of robotic surgical system (add-on)
- ICD-10 M16.11: Primary osteoarthritis, right hip
- ICD-10 M16.12: Primary osteoarthritis, left hip
- ICD-10 M16.0: Bilateral primary osteoarthritis of hip
- ICD-10 M87.051: Idiopathic aseptic necrosis of right femur
- ICD-10 M87.052: Idiopathic aseptic necrosis of left femur
- Include laterality modifiers where applicable

Only generate codes for VERIFIED findings and completed steps.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "type": "pathology",
      "structure": "acetabulum",
      "description": "Severe osteoarthritis with posterior osteophyte and subchondral cyst",
      "location": "posterior acetabular wall",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "S1",
      "verified": true,
      "phase": "acetabular_preparation",
      "type": "robotic_assisted_reaming",
      "details": "Sequential reaming within haptic boundaries to 54mm",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "components": {{
    "acetabular_shell": {{"size": "54mm", "type": "press-fit", "verified": true}},
    "liner": {{"type": "standard", "verified": true}},
    "femoral_stem": {{"size": "5", "type": "cementless", "verified": true}},
    "femoral_head": {{"size_mm": "36", "neck_length": "standard", "verified": true}}
  }},
  "navigation_final": {{
    "cup_inclination_deg": 42,
    "cup_anteversion_deg": 18,
    "leg_length_change_mm": 3,
    "offset_change_mm": 2,
    "within_lewinnek_safe_zone": true,
    "verified": true
  }},
  "negative_findings": [
    "No acetabular wall fracture observed",
    "No calcar fracture during stem insertion",
    "Abductor mechanism intact"
  ],
  "rejections": [
    {{
      "finding_id": "F3",
      "claimed": "what was claimed",
      "video_position": "MM:SS",
      "observation": "what you actually observed at this position"
    }}
  ],
  "billing_codes": {{
    "cpt_codes": [{{"code": "27130", "description": "Total hip arthroplasty", "justification": "Complete THA performed with all components implanted"}}, {{"code": "S2900", "description": "Robotic surgical system", "justification": "Mako robotic system used for acetabular preparation"}}],
    "icd10_codes": [{{"code": "M16.11", "description": "Primary osteoarthritis, right hip", "justification": "Severe OA confirmed on acetabular and femoral head inspection"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt — Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a Mako robotic-assisted total hip arthroplasty.

**VIDEO:** {video_duration_formatted}

**VERIFIED FINDINGS:**
{verified_findings}

**QUALITY METRICS:**
{quality_metrics}

**OBSERVATIONS FROM ANALYSIS:**
{tier_summary}

**TASK:** Write a concise clinical procedure summary (6-10 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, approach, registration, acetabular preparation (robotic-assisted), cup implantation with position, liner type, femoral preparation, trial reduction results, final components, navigation results, Lewinnek safe zone compliance
- Be specific about components (e.g., "54mm press-fit acetabular shell at 42° inclination, 18° anteversion")
- Include navigation data (cup position, leg length change, offset change)
- Document approach and approach-specific details
- Include safety confirmation (no fractures, no nerve injury, stable reduction)
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Registration was verified before robotic-assisted steps
2. Cup position was verified against plan (Lewinnek safe zone)
3. Trial reduction was performed with stability/ROM/leg length assessment
4. All components were properly implanted

**COMPONENT DOCUMENTATION (CRITICAL):**
The summary MUST include all implanted components with sizes/types.

**CRITICAL: Trust the verified findings data.** Do not infer or assume steps not listed.

**GOOD EXAMPLE:**
"Mako robotic-assisted total hip arthroplasty was performed on the right hip via a posterior approach with the patient in left lateral decubitus position. Pelvic and femoral arrays were placed and registration was completed with checkpoint verification confirming acceptable accuracy. The CT-based plan targeted cup inclination of 40° and anteversion of 20° with planned leg length restoration of 4mm. Following capsulotomy and femoral neck osteotomy, acetabular preparation was performed using the Mako robotic arm with sequential reaming within haptic boundaries. A 54mm press-fit acetabular shell was implanted at 42° inclination and 18° anteversion, within the Lewinnek safe zone, followed by a standard polyethylene liner. Femoral preparation was performed with sequential manual broaching. Trial reduction demonstrated stable hip with full range of motion, no impingement, and navigation-confirmed leg length equalization within 2mm. Final components included a size 5 cementless femoral stem with a 36mm ceramic femoral head on standard neck length. The hip was reduced and found to be stable in all tested positions. No complications were encountered; estimated blood loss was 250ml."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation → Verification → Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a Mako robotic-assisted total hip arthroplasty into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, phase identification, navigation readings, instruments
- Deep (60s windows): Detailed phase analysis, Mako system status, component observations, approach details
- Short (5min windows): Aggregated phase progression, navigation data tracking, component tracking
- Long (15min windows): Comprehensive summaries with findings, steps, components, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and step IDs (S1, S2, ...)
- Include tier_sources for each finding/step (which tier(s) reported it)
- Track all navigation readings and identify final values
- Document all components (trial and final) with sizes/types
- Verify Lewinnek safe zone compliance
- Include registration quality assessment
- Document approach used and approach-specific considerations
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "type": "pathology",
      "structure": "acetabulum",
      "description": "Severe osteoarthritis with osteophytes and subchondral cysts",
      "location": "acetabulum",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "steps_completed": [
    {{
      "id": "S1",
      "phase": "registration",
      "description": "Pelvic and femoral registration completed with checkpoint verification",
      "details": "All checkpoints passed, accuracy acceptable",
      "instruments_used": ["registration probe", "pelvic array", "femoral array"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_2", "short_1", "long_1"]
    }}
  ],
  "negative_findings": [
    "No acetabular wall fracture during preparation",
    "No calcar fracture during stem insertion",
    "Abductor mechanism intact"
  ],
  "registration": {{
    "pelvic_array": "placed and verified",
    "femoral_array": "placed and verified",
    "surface_registration": "completed",
    "checkpoint_verification": "passed",
    "accuracy": "acceptable"
  }},
  "navigation_data": {{
    "plan_targets": {{
      "cup_inclination_deg": 40,
      "cup_anteversion_deg": 20,
      "leg_length_target_mm": 4,
      "offset_target_mm": 2
    }},
    "achieved": {{
      "cup_inclination_deg": 42,
      "cup_anteversion_deg": 18,
      "leg_length_change_mm": 3,
      "offset_change_mm": 2
    }},
    "within_lewinnek_safe_zone": true
  }},
  "components": {{
    "acetabular_shell": {{"size": "54mm", "type": "press-fit"}},
    "liner": {{"type": "standard", "size": "54mm"}},
    "femoral_stem": {{"size": "5", "type": "cementless"}},
    "femoral_head": {{"size_mm": "36", "neck_length": "standard", "material": "ceramic"}},
    "trial_components_used": ["trial stem size 4", "trial stem size 5", "trial head 36mm +0"]
  }},
  "phase_completeness": {{
    "positioning": true,
    "registration": true,
    "plan_review": true,
    "approach_exposure": true,
    "neck_osteotomy": true,
    "acetabular_preparation": true,
    "cup_implantation": true,
    "liner_placement": true,
    "femoral_preparation": true,
    "trial_reduction": true,
    "final_implantation": true,
    "reduction_closure": true
  }},
  "approach": "posterior",
  "operative_side": "right hip",
  "positioning": {{
    "patient_position": "left lateral decubitus",
    "mako_setup": "robotic arm at operative side"
  }},
  "perioperative": {{
    "ebl_estimate": "250ml",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "instruments_detected": ["Mako robotic arm", "registration probe", "acetabular reamer", "broach", "cup impactor", "mallet"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "27130", "description": "Total hip arthroplasty", "justification": "string"}}, {{"code": "S2900", "description": "Robotic surgical system", "justification": "string"}}],
    "icd10_codes": [{{"code": "M16.11", "description": "Primary osteoarthritis, right hip", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported cup inclination 38°, Long_1 reported 42°", "resolution": "Used 42° from Long tier (final reading after cup seated)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated Mako robotic-assisted THA report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. Either VERIFY (the finding exists) or REJECT (not seen / misidentified)
4. If verified but details need correction, include corrected details

For EACH step (S1, S2, ...):
1. Seek to the reported timestamp range
2. Observe whether the step actually completes
3. Verify or reject — remember: instrument visibility is NOT step completion

**COMPONENT VERIFICATION:**
- Can component sizes be confirmed from packaging, navigation display, or direct visualization?
- Are trial vs final components correctly distinguished?
- Is the reported cup position (inclination°, anteversion°) consistent with navigation display?
- Is the reported leg length change consistent with navigation display?

**NAVIGATION VERIFICATION:**
- Verify final cup inclination and anteversion against navigation display
- Verify leg length and offset changes
- Confirm Lewinnek safe zone compliance (inclination 30°–50°, anteversion 5°–25°)

**REGISTRATION VERIFICATION:**
- Was registration actually completed (not just arrays placed)?
- Did checkpoint verification actually pass?

**SAFETY VERIFICATION:**
- Any haptic boundary violations during reaming?
- Any fractures (acetabular wall, calcar)?
- Nerve integrity (sciatic for posterior, femoral for anterior)?
- Dislocation events during trial or final reduction?
- Any leg length discrepancy concerns?
- Cup position within Lewinnek safe zone?

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "type": "pathology",
      "structure": "acetabulum",
      "description": "Severe OA confirmed with osteophytes and subchondral cysts",
      "location": "acetabulum",
      "timestamp": "MM:SS",
      "verification_note": "Osteophytes clearly visible during acetabular exposure"
    }}
  ],
  "verified_steps": [
    {{
      "id": "S1",
      "verified": true,
      "phase": "acetabular_preparation",
      "technique": "robotic_assisted_reaming",
      "details": "Sequential reaming within haptic boundaries to 54mm confirmed",
      "instruments_used": ["Mako robotic arm", "acetabular reamer"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Robotic arm engaged, reaming within green haptic zone observed"
    }}
  ],
  "verified_components": {{
    "acetabular_shell": {{"size": "54mm", "type": "press-fit", "verified": true, "note": "Size confirmed on navigation display"}},
    "liner": {{"type": "standard", "verified": true}},
    "femoral_stem": {{"size": "5", "type": "cementless", "verified": true}},
    "femoral_head": {{"size_mm": "36", "neck_length": "standard", "verified": true}}
  }},
  "verified_navigation": {{
    "cup_inclination_deg": 42,
    "cup_anteversion_deg": 18,
    "leg_length_change_mm": 3,
    "offset_change_mm": 2,
    "within_lewinnek_safe_zone": true,
    "verified": true,
    "verification_note": "Final readings confirmed on navigation display"
  }},
  "verified_negative_findings": [
    "No acetabular wall fracture — confirmed at 35:20",
    "No calcar fracture — confirmed during stem insertion at 52:00",
    "Abductor mechanism intact — confirmed at closure"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "type": "anatomical",
      "structure": "labrum",
      "description": "Degenerative labral tear noted during acetabular exposure",
      "location": "superior labrum",
      "timestamp": "MM:SS"
    }}
  ],
  "rejections": [
    {{
      "id": "F3",
      "claimed": "what was claimed",
      "observation": "what was actually observed at that timestamp"
    }}
  ],
  "phase_completeness": {{
    "positioning": {{"completed": true, "confidence": "high"}},
    "registration": {{"completed": true, "confidence": "high"}},
    "plan_review": {{"completed": true, "confidence": "medium"}},
    "approach_exposure": {{"completed": true, "confidence": "high"}},
    "neck_osteotomy": {{"completed": true, "confidence": "high"}},
    "acetabular_preparation": {{"completed": true, "confidence": "high"}},
    "cup_implantation": {{"completed": true, "confidence": "high"}},
    "liner_placement": {{"completed": true, "confidence": "medium"}},
    "femoral_preparation": {{"completed": true, "confidence": "high"}},
    "trial_reduction": {{"completed": true, "confidence": "high"}},
    "final_implantation": {{"completed": true, "confidence": "high"}},
    "reduction_closure": {{"completed": true, "confidence": "high"}}
  }},
  "standard_of_care": {{
    "registration_verified_before_robotic_steps": true,
    "registration_verified_justification": "string",
    "cup_position_verified_against_plan": true,
    "cup_position_verified_justification": "string",
    "trial_reduction_performed": true,
    "trial_reduction_justification": "string",
    "stability_testing_performed": true,
    "stability_testing_justification": "string",
    "leg_length_assessed": true,
    "leg_length_assessed_justification": "string"
  }},
  "positioning": {{
    "patient_position": "left lateral decubitus",
    "operative_side": "right hip",
    "approach": "posterior"
  }},
  "perioperative": {{
    "ebl_estimate": "250ml",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "27130", "description": "Total hip arthroplasty", "justification": "Complete primary THA performed"}}, {{"code": "S2900", "description": "Robotic surgical system", "justification": "Mako robotic system used for acetabular preparation"}}],
    "icd10_codes": [{{"code": "M16.11", "description": "Primary osteoarthritis, right hip", "justification": "Severe OA confirmed on direct visualization"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a Mako robotic-assisted total hip arthroplasty based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (6-10 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning, approach, registration, acetabular preparation (robotic-assisted with haptic guidance), cup implantation with position (inclination°, anteversion°), liner type, femoral preparation (manual broaching), trial reduction results (stability, ROM, leg length), final components with sizes, navigation results, Lewinnek safe zone compliance
- Be specific about components (e.g., "54mm press-fit acetabular shell at 42° inclination, 18° anteversion")
- Include navigation data (leg length change, offset change)
- Explicitly state safety confirmations (no fractures, no nerve injury, stable reduction)
- Include standard of care confirmation (registration verified, cup position verified, trial reduction performed)
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Registration was verified (checkpoint verification passed) before robotic-assisted steps
2. Cup position was verified against plan and within Lewinnek safe zone
3. Trial reduction was performed with stability, ROM, and leg length assessment
4. All final components were properly implanted

**COMPONENT DOCUMENTATION (CRITICAL):**
The summary MUST include all implanted components with sizes/types:
- Acetabular shell (size, fixation)
- Liner (type)
- Femoral stem (size, type)
- Femoral head (size, neck length)

**CRITICAL: Trust the verified findings data.** Do not infer or assume steps not listed.
Do not contradict the structured data.

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# Procedure Summary Schema (for Gemini structured output)
# ============================================================================

PROCEDURE_SUMMARY_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "procedure_type": {"type": "STRING", "description": "Mako robotic-assisted total hip arthroplasty"},
        "operative_side": {"type": "STRING", "description": "Right or left hip"},
        "approach": {"type": "STRING", "description": "Surgical approach (posterior, direct anterior, anterolateral)"},
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "mako_elements": {"type": "STRING", "description": "Mako-specific elements used in this phase"},
                },
                "required": ["phase_name", "start_time", "end_time"],
            },
        },
        "registration": {
            "type": "OBJECT",
            "description": "Mako registration details",
            "properties": {
                "pelvic_array": {"type": "STRING"},
                "femoral_array": {"type": "STRING"},
                "surface_registration": {"type": "STRING"},
                "checkpoint_verification": {"type": "STRING"},
                "accuracy": {"type": "STRING"},
            },
        },
        "navigation_data": {
            "type": "OBJECT",
            "description": "Final navigation readings",
            "properties": {
                "cup_inclination_deg": {"type": "NUMBER"},
                "cup_anteversion_deg": {"type": "NUMBER"},
                "leg_length_change_mm": {"type": "NUMBER"},
                "offset_change_mm": {"type": "NUMBER"},
                "within_lewinnek_safe_zone": {"type": "BOOLEAN"},
            },
        },
        "findings": {
            "type": "ARRAY",
            "description": "Pathology and anatomical findings",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Finding ID (F1, F2, etc.)"},
                    "type": {"type": "STRING", "description": "pathology, bone_quality, anatomical_variant"},
                    "structure": {"type": "STRING", "description": "Anatomical structure"},
                    "description": {"type": "STRING", "description": "Detailed finding description"},
                    "location": {"type": "STRING", "description": "Specific anatomical location"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },
        "negative_findings": {
            "type": "ARRAY",
            "description": "Safety confirmations and negative findings — REQUIRED",
            "items": {"type": "STRING"},
        },
        "techniques_performed": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Step ID (S1, S2, etc.)"},
                    "name": {"type": "STRING"},
                    "phase": {"type": "STRING", "description": "Procedural phase"},
                    "details": {"type": "STRING"},
                    "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "mako_assisted": {"type": "BOOLEAN", "description": "Whether this step used robotic assistance"},
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["name"],
            },
        },
        "components": {
            "type": "OBJECT",
            "description": "Implanted components",
            "properties": {
                "acetabular_shell": {
                    "type": "OBJECT",
                    "properties": {
                        "size": {"type": "STRING"},
                        "type": {"type": "STRING"},
                        "fixation": {"type": "STRING", "description": "press-fit or cemented"},
                        "manufacturer": {"type": "STRING"},
                    },
                },
                "liner": {
                    "type": "OBJECT",
                    "properties": {
                        "type": {"type": "STRING", "description": "standard, elevated_rim, constrained, dual_mobility"},
                        "size": {"type": "STRING"},
                        "material": {"type": "STRING"},
                    },
                },
                "femoral_stem": {
                    "type": "OBJECT",
                    "properties": {
                        "size": {"type": "STRING"},
                        "type": {"type": "STRING", "description": "cemented or cementless"},
                        "taper": {"type": "STRING"},
                        "manufacturer": {"type": "STRING"},
                    },
                },
                "femoral_head": {
                    "type": "OBJECT",
                    "properties": {
                        "size_mm": {"type": "STRING", "description": "28, 32, 36, or 40"},
                        "neck_length": {"type": "STRING", "description": "short, standard, long, extra-long"},
                        "material": {"type": "STRING", "description": "ceramic, cobalt-chrome, oxidized zirconium"},
                    },
                },
            },
        },
        "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
        "implants_devices": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "name": {"type": "STRING"},
                    "manufacturer": {"type": "STRING"},
                    "size": {"type": "STRING"},
                    "quantity": {"type": "INTEGER"},
                },
                "required": ["name"],
            },
        },
        "standard_of_care_confirmation": {
            "type": "OBJECT",
            "description": "Verification that standard of care was met",
            "properties": {
                "registration_verified_before_robotic_steps": {"type": "BOOLEAN"},
                "registration_verified_justification": {"type": "STRING"},
                "cup_position_verified_against_plan": {"type": "BOOLEAN"},
                "cup_position_verified_justification": {"type": "STRING"},
                "within_lewinnek_safe_zone": {"type": "BOOLEAN"},
                "lewinnek_justification": {"type": "STRING"},
                "trial_reduction_performed": {"type": "BOOLEAN"},
                "trial_reduction_justification": {"type": "STRING"},
                "stability_testing_performed": {"type": "BOOLEAN"},
                "stability_testing_justification": {"type": "STRING"},
                "leg_length_assessed": {"type": "BOOLEAN"},
                "leg_length_assessed_justification": {"type": "STRING"},
            },
        },
        "phase_completeness": {
            "type": "OBJECT",
            "description": "Which procedural phases were completed",
            "properties": {
                "positioning": {"type": "BOOLEAN"},
                "registration": {"type": "BOOLEAN"},
                "plan_review": {"type": "BOOLEAN"},
                "approach_exposure": {"type": "BOOLEAN"},
                "neck_osteotomy": {"type": "BOOLEAN"},
                "acetabular_preparation": {"type": "BOOLEAN"},
                "cup_implantation": {"type": "BOOLEAN"},
                "liner_placement": {"type": "BOOLEAN"},
                "femoral_preparation": {"type": "BOOLEAN"},
                "trial_reduction": {"type": "BOOLEAN"},
                "final_implantation": {"type": "BOOLEAN"},
                "reduction_closure": {"type": "BOOLEAN"},
            },
        },
        "positioning": {
            "type": "OBJECT",
            "description": "Patient positioning and setup",
            "properties": {
                "patient_position": {"type": "STRING"},
                "operative_side": {"type": "STRING"},
                "mako_setup": {"type": "STRING"},
            },
        },
        "perioperative": {
            "type": "OBJECT",
            "description": "Perioperative data estimates",
            "properties": {
                "ebl_estimate": {"type": "STRING"},
                "procedure_duration": {"type": "STRING"},
            },
        },
        "billing_codes": {
            "type": "OBJECT",
            "properties": {
                "cpt_codes": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "code": {"type": "STRING"},
                            "description": {"type": "STRING"},
                            "justification": {"type": "STRING"},
                        },
                        "required": ["code", "justification"],
                    },
                },
                "icd10_codes": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "code": {"type": "STRING"},
                            "description": {"type": "STRING"},
                            "justification": {"type": "STRING"},
                        },
                        "required": ["code", "justification"],
                    },
                },
                "modifiers": {"type": "ARRAY", "items": {"type": "STRING"}},
            },
            "required": ["cpt_codes", "icd10_codes"],
        },
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure suitable for operative documentation"},
        "operative_attestation": {"type": "STRING", "description": "Placeholder for surgeon-customizable attestation language"},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},
        "estimated_blood_loss": {"type": "STRING"},
    },
    "required": [
        "procedure_type",
        "operative_side",
        "approach",
        "findings",
        "negative_findings",
        "components",
        "navigation_data",
        "standard_of_care_confirmation",
        "billing_codes",
        "procedure_summary",
    ],
}
