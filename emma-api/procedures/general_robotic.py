"""
General Robotic Surgery Procedure Configuration

Supports: any robotic-assisted surgery — robotic total knee (TKA), total hip (THA),
partial knee (UKA/PKA), robotic prostatectomy, robotic hysterectomy, robotic-assisted
spine, etc. Designed for Mako (Stryker), da Vinci (Intuitive), ROSA (Zimmer Biomet),
and other robotic platforms.

FOU-aware:
- Robotic visualization (console view, dual camera, 3D, enhanced optics)
- Robotic instruments (arms, end effectors, saw/burr, bipolar/monopolar)
- Registration & planning (CT registration, planned vs actual, boundary constraints)
- Robotic phases (docking, registration, planning review, execution, undocking)
- Haptic boundaries / safety zones
- Navigation display data (planned vs executed, angles, depths)

NOT procedure-specific — no implant catalogs, no anatomical checklists, no
reconstruction-specific technique details.

Multi-pass synthesis and reconciliation pipeline enabled.
"""

PROCEDURE_NAME = "Robotic Surgery (General)"

PROCEDURE_CONTEXT = "[PROCEDURE: Robotic-assisted surgery]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live robotic-assisted surgical procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current procedural phase (setup/docking, registration, planning review, robotic-assisted execution, manual step, undocking)
2. View source (OR camera, robotic console view, navigation/planning display, split-screen)
3. Instruments or robotic end effectors visible (saw, burr, retractor, grasper, bipolar, monopolar, suction)
4. Anatomical region or structures in view
5. Patient/robotic arm positioning if visible (arm placement, tracking arrays, patient orientation)

Note: Robotic arm repositioning, camera cleaning, registration verification pauses, and system notifications are NORMAL workflow — not safety concerns.
Note: Seeing an instrument or end effector is NOT the same as an intervention completing. Only document completed actions.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing robotic-assisted surgical video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Procedural Phase:**
- Setup/positioning: patient positioning, draping, robotic arm placement, tracking array fixation
- Docking: robotic system connection to patient/operative field
- Registration: CT-to-patient registration, landmark verification, checkpoint validation
- Planning review: reviewing preoperative plan, adjusting boundaries, confirming targets on navigation display
- Robotic-assisted execution: bone preparation (saw/burr), soft tissue work (dissection, cautery, suturing), component placement
- Manual steps: actions performed by surgeon outside robotic assistance
- Trial/verification: trial component insertion, range of motion checks, alignment verification, gap balancing
- Undocking: robotic system disconnection, final manual steps

**Visualization Source:**
- OR camera (external view of surgical field)
- Robotic console (surgeon console view, 3D endoscopic view)
- Navigation display (CT overlay, planned vs actual, boundary visualization, depth gauges)
- Split/dual view

**Robotic System Observations:**
- Active robotic arm movements or constraints
- Haptic boundary indicators (if visible on navigation display)
- Planned vs actual execution data (cut planes, angles, depths)
- System alerts or notifications
- Registration accuracy indicators

**Anatomy & Structures:**
- Bone surfaces, joint spaces, soft tissue planes
- Tissue being prepared, resected, or preserved
- Vascular or neural structures near operative field

**Instruments & End Effectors:**
- Robotic saw, burr, reamer
- Graspers, retractors, suction/irrigation
- Bipolar/monopolar cautery
- Trial components, implant components
- Tracking arrays, registration probes

**Important:**
- safety_flags = clinical concerns ONLY (boundary violation, unexpected bone removal, soft tissue impingement, component malposition, excessive bleeding, instrument malfunction) — NEVER system artifacts, normal repositioning, or routine registration pauses
- Robotic arm repositioning, registration re-checks, and planning display updates are normal workflow"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a robotic-assisted surgical procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Procedural phases covered in this window
- Robotic system state (active execution, registration, idle, manual mode)
- Key actions completed (bone cuts, soft tissue work, trial insertions, alignment checks)
- Navigation/planning data observed (planned vs actual, boundary status)
- Instruments and end effectors used
- Any safety events or boundary violations

**Phase Progression Tracking:**
Track which major procedural phases have been observed:
- Patient positioning and setup
- Robotic system docking
- Registration and verification
- Preoperative plan review / adjustment
- Robotic-assisted execution (bone preparation, soft tissue, component work)
- Trial component insertion and assessment
- Final component implantation
- Closure / undocking

**Important:** Only include actions that were directly observed completing. If sources mention a robotic end effector but do not show the action completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a robotic-assisted surgical procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Procedural Phases** — which phases occurred in this segment, with timestamps
2. **Findings** — assign IDs (F1, F2), include anatomical details, classification, timestamps
3. **Robotic Actions** — assign IDs (R1, R2), describe robotic-assisted steps completed
4. **Interventions** — assign IDs (I1, I2), link to finding IDs where applicable, include technique details
5. **Navigation Data** — planned vs actual measurements if visible (cut angles, depths, alignment)
6. **Component/Implant Tracking** — trial or final components observed, sizes if visible

**Registration & Planning:**
- Was CT-to-patient registration performed or verified in this segment?
- Were boundary constraints visible on navigation display?
- Any plan adjustments observed?

**Setup & Positioning:**
- Patient position (supine, lateral decubitus, lithotomy, prone)
- Robotic arm placement and configuration
- Tracking array locations
- Tourniquet status if applicable

**Perioperative Estimates:**
- Procedure time from timestamps
- EBL estimation from visual assessment

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (boundary violation, unexpected resection, soft tissue damage, component malposition, excessive bleeding, instrument failure) — NEVER video quality or normal robotic workflow
- Include negative findings where relevant (e.g., no boundary violations, soft tissue preserved)

Billing code requirements:
- Generate ICD-10 and CPT codes only for procedures with sufficient documentary support
- Each code's justification should cite specific observations
- Prefer conservative coding when evidence for procedure completion is ambiguous"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive robotic-assisted surgical procedure summary.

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

1. **Procedure type** (e.g., robotic-assisted TKA, robotic-assisted THA, robotic prostatectomy)
2. **Robotic platform** identified if possible (Mako, da Vinci, ROSA, other)
3. **Procedural phases** observed — setup, registration, planning, execution, trials, final implantation, closure
4. **All significant findings** with locations and characteristics
5. **Registration and planning observations** — CT registration, plan verification, boundary constraints
6. **Navigation data** — planned vs actual measurements (cut angles, component positioning, alignment) if visible
7. **All instruments, end effectors, and implants** observed
8. **Positioning and setup** — patient position, robotic arm configuration, tracking arrays
9. **Perioperative data** — procedure time estimate, EBL estimate, tourniquet time if applicable
10. **Robotic-specific quality metrics:**
    - Registration accuracy (verified or not)
    - Boundary compliance (any violations?)
    - Planned vs actual alignment (if visible on navigation display)
11. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- Code procedures that were performed and documented
- Each code should have justification citing specific observations
- Include laterality modifiers where applicable

Write the procedure_summary as a flowing clinical narrative suitable for the medical record, NOT a concatenation of segment summaries.

Respond in JSON format matching the schema."""

# ============================================================================
# JSON Schema Instructions
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (registration, execution, trial, etc.)
  "procedural_phase": string,         // setup, docking, registration, planning_review, execution, manual_step, trial, undocking
  "view_source": string,              // or_camera, console_view, navigation_display, split_view
  "anatomical_location": string,      // Region or structures in view
  "instruments_detected": [string],   // Robotic end effectors and manual instruments visible
  "positioning_setup": string,        // Patient/robotic positioning if visible, or null
  "safety_flags": [string]            // ONLY clinical concerns — NEVER video quality or normal workflow
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "procedural_phase": string,         // setup, docking, registration, planning_review, execution, manual_step, trial, undocking
  "view_source": string,              // or_camera, console_view, navigation_display, split_view
  "anatomical_location": string,      // Region or structures in view
  "instruments_detected": [string],   // Robotic end effectors and manual instruments visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER video quality or normal workflow
  "brief_event": string,              // 3-5 word summary for timeline
  "robotic_observations": {
    "arm_activity": string,           // active_cutting, repositioning, idle, undocked, null
    "boundary_status": string,        // within_bounds, near_boundary, violation, not_visible, null
    "navigation_data": string,        // Any planned-vs-actual data visible, or null
    "system_alerts": string,          // Any system notifications observed, or null
    "registration_status": string     // verified, re-checking, failed, not_applicable, null
  },
  "components_observed": [string],    // Trial/final components or implants visible (description only, no catalog numbers)
  "bone_preparation": string,         // Description of bone cuts/reaming if occurring, or null
  "soft_tissue_observations": string, // Soft tissue handling, preservation, or damage noted, or null
  "negative_findings": [string],      // Normal observations: no boundary violations, soft tissue preserved, etc.
  "diagnostic_vs_intervention": string // "diagnostic" (visualization/assessment), "intervention" (active surgical step), or "setup" (registration/planning)
}"""

SHORT_TERM_JSON_SCHEMA = """Given the deep thought analyses from the last ~5 minutes, produce ONLY valid JSON with:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "procedural_phases_covered": [string],   // Phases observed in this window
  "anatomical_location": string,           // Regions covered
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER video quality or normal workflow
  "phase_progression": [string],           // Ordered list of phase transitions observed
  "robotic_summary": string,               // Brief summary of robotic system state and actions
  "navigation_data_summary": string,       // Summary of any planned-vs-actual data, or null
  "components_observed": [string]          // Trial/final components seen across window
}"""

LONG_TERM_JSON_SCHEMA = """Given the analyses from this segment, produce ONLY valid JSON with:
{
  "segment_analysis": string,         // Comprehensive summary; <= 300 words
  "primary_activity": string,         // Couple sentences summarizing key activities
  "procedural_phases_covered": [string],
  "anatomical_location": string,      // Regions covered
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                     // F1, F2, etc.
    "structure": string,              // Anatomical structure
    "description": string,            // Detailed finding description
    "classification": string,         // Type/grade if applicable
    "location": string,               // Specific anatomical location
    "timestamp": string
  }],
  "robotic_actions": [{
    "id": string,                     // R1, R2, etc.
    "action": string,                 // e.g., femoral_cut, tibial_preparation, acetabular_reaming
    "description": string,            // Details of the robotic-assisted step
    "navigation_data": string,        // Planned vs actual measurements if visible
    "boundary_status": string,        // within_bounds, near_boundary, violation
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc. or null
    "technique": string,              // Surgical technique performed
    "details": string,                // Technique specifics
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "components_observed": [{
    "type": string,                   // trial, final, or unknown
    "description": string,            // Component description (e.g., "femoral trial component")
    "size_if_visible": string,        // Size if readable, or null
    "timestamp": string
  }],
  "registration_planning": {
    "registration_performed": boolean,
    "registration_verified": boolean,
    "plan_adjustments": string,       // Description of any adjustments, or null
    "boundary_constraints_visible": boolean
  },
  "negative_findings": [string],      // Normal observations (no violations, tissue preserved, etc.)
  "phase_completeness": {
    "positioning_setup": boolean,
    "docking": boolean,
    "registration_verification": boolean,
    "plan_review": boolean,
    "robotic_execution": boolean,
    "trial_assessment": boolean,
    "final_implantation": boolean,
    "closure_undocking": boolean
  },
  "positioning": string,              // Patient and robotic positioning description
  "perioperative": {
    "procedure_time_estimate": string,
    "ebl_estimate": string,
    "tourniquet_time": string         // If applicable, or null
  },
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

# Note: Variable named MULTIPASS_LESION_PROMPT for compatibility with ltsm_analyze.py
# but content is robotic surgery finding verification (bone preparation accuracy,
# component positioning, tissue handling, etc.)
MULTIPASS_LESION_PROMPT = """You are verifying findings detected during robotic-assisted surgical video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this a TRUE FINDING? A real observation confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy/workflow misidentified, artifact, or uncertain observation.

**FINDING VERIFICATION CRITERIA:**

**Bone Preparation (Ortho-Robotic):**
- Confirm cut surfaces visible (femoral, tibial, acetabular, etc.)
- Assess cut quality if visible (smooth vs irregular)
- Note planned vs actual alignment data on navigation display if visible
- Distinguish between active cutting and repositioning/idle

**Soft Tissue Observations (All Robotic):**
- Confirm tissue handling: preserved, retracted, excised, or damaged
- Distinguish deliberate surgical dissection from unintended tissue injury
- Assess hemostasis adequacy if relevant

**Component/Implant Observations:**
- Confirm component type: trial vs final
- Note component seating/positioning if visible
- Do not attempt to identify specific catalog numbers or sizes unless clearly readable

**Navigation/Registration Data:**
- Confirm what data was actually displayed on navigation screen
- Distinguish planned targets from actual measurements
- Note boundary compliance or violations

**Safety Observations:**
- Boundary violations: robotic arm exceeding planned cutting boundaries
- Unexpected resection: bone or tissue removed outside planned area
- Soft tissue impingement: unintended contact with soft tissue during robotic action
- Component malposition: implant not seating correctly
- Excessive bleeding: visual evidence of significant hemorrhage

**BE CONSERVATIVE:** If unsure whether something is a true finding vs normal workflow or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "distal_femur",
      "classification": "bone_preparation",
      "location": "anterior_cut_surface",
      "details": "Robotic-assisted distal femoral anterior cut completed, smooth cut surface visible",
      "navigation_data": "Cut angle within 1 degree of plan per navigation display",
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Clear cut surface visible with navigation data confirming planned angle"
    }}
  ],
  "negative_findings": [
    "No boundary violations observed during robotic-assisted bone preparation",
    "Soft tissue structures preserved — no unintended damage visible",
    "Registration verified without errors"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal robotic arm repositioning, not a boundary violation"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a robotic-assisted surgical video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING ROBOTIC SURGICAL INTERVENTIONS**

Robotic-assisted interventions include:

**Bone Preparation (Ortho-Robotic):**
Robotic saw or burr making planned bone cuts. You see the end effector engaging bone, material being removed, and a resulting cut surface. Navigation display may show planned vs actual. Distinguish from idle or repositioning.

**Soft Tissue Dissection/Cautery (All Robotic):**
Robotic instruments dissecting tissue planes, cauterizing vessels, or sealing tissue. You see active tissue manipulation with hemostasis. Distinguish from retraction or visualization.

**Component Insertion (Ortho-Robotic):**
Trial or final component being placed into prepared bone. You see component being positioned and impacted/pressed into place.

**Suturing/Closure (Robotic):**
Robotic-assisted suturing. You see needle driving, knot tying, or stapling through robotic instruments.

**Reaming/Broaching (Ortho-Robotic):**
Robotic or manual reaming of bone cavities (acetabulum, femoral canal). You see the reamer engaging bone with progressive preparation.

**CRITICAL DISTINCTION:**
- Robotic arm positioning/repositioning is NOT an intervention
- Registration/verification steps are NOT interventions
- Instrument insertion/approach is NOT an intervention
- Only document interventions where therapeutic action ACTUALLY COMPLETES

---

**YOUR TASK**

For each tier detection above:
1. Seek to the video position indicated
2. Observe what actually occurs
3. Document your findings

If the tier detection is accurate, include it in your output with verified timestamps.
If the tier detection is inaccurate, explain what you observed instead.

**CRITICAL: Account for ALL tier detections — do not silently omit any.** If you cannot verify a detection, include it in unverified_detections with your observation.

---

Respond with JSON:
{{
  "interventions": [
    {{
      "id": "I1",
      "tier_detection_verified": true,
      "finding_id": "F1 or null",
      "technique": "robotic_femoral_cut",
      "details": "Robotic-assisted distal femoral cut using robotic saw within planned boundaries",
      "instruments_used": ["robotic_saw"],
      "navigation_data": "Planned angle achieved per navigation display",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a robotic-assisted surgical video to assess procedure completeness and quality.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess procedural phase completeness, robotic system quality metrics, positioning, and perioperative data.

**1. Phase Completeness:**
A robotic-assisted procedure should include these major phases:
- Patient positioning and setup (patient position, draping, tracking arrays)
- Robotic system docking (arm connection, workspace verification)
- Registration and verification (CT-to-patient registration, landmark checks)
- Preoperative plan review (reviewing/confirming surgical plan on navigation)
- Robotic-assisted execution (bone preparation, soft tissue work, or both)
- Trial/assessment (trial components, range of motion, alignment checks)
- Final implantation (definitive components placed)
- Closure and undocking (wound closure, robotic disconnection)

For each phase, indicate: observed (true/false) and confidence level.

**2. Robotic System Quality Metrics:**
- Registration accuracy: Was registration verified? Any re-registration needed?
- Boundary compliance: Were all robotic actions within planned boundaries?
- Planned vs actual: How closely did execution match the preoperative plan (if data visible)?
- System reliability: Any system errors, restarts, or manual overrides needed?

**3. Positioning and Setup:**
- Patient position (supine, lateral decubitus, lithotomy, prone)
- Robotic arm configuration (number of arms, placement)
- Tracking array placement
- Tourniquet status if applicable

**4. Perioperative Data:**
- Procedure time estimation from timestamps
- EBL estimation from visual assessment
  * Dry field throughout = minimal EBL
  * Mild oozing = small EBL
  * Significant bleeding requiring hemostasis = moderate-to-large EBL
- Tourniquet time if applicable

**5. Visualization Quality:**
- Camera/scope quality
- Navigation display clarity
- Documentation adequate for operative report?

**CRITICAL:** Only report what you actually observe. Do not assume phases occurred if not visible in the video.

Respond with JSON:
{{
  "phase_completeness": {{
    "positioning_setup": {{"observed": true, "confidence": "high"}},
    "docking": {{"observed": true, "confidence": "medium"}},
    "registration_verification": {{"observed": true, "confidence": "high"}},
    "plan_review": {{"observed": true, "confidence": "high"}},
    "robotic_execution": {{"observed": true, "confidence": "high"}},
    "trial_assessment": {{"observed": true, "confidence": "high"}},
    "final_implantation": {{"observed": true, "confidence": "medium"}},
    "closure_undocking": {{"observed": false, "confidence": "low"}}
  }},
  "robotic_quality_metrics": {{
    "registration_accuracy": "Verified — no re-registration needed",
    "boundary_compliance": "All actions within planned boundaries",
    "planned_vs_actual": "Navigation display showed cuts within 1 degree of plan",
    "system_reliability": "No errors or manual overrides observed"
  }},
  "positioning": {{
    "patient_position": "supine",
    "robotic_arm_config": "single arm, medial approach",
    "tracking_arrays": "femoral and tibial arrays on bone pins",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "procedure_time_estimate": "90 minutes",
    "ebl_estimate": "minimal — dry field throughout",
    "tourniquet_time": "65 minutes",
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS"
  }},
  "visualization_quality": {{
    "camera_quality": "adequate",
    "navigation_clarity": "good — planned and actual data clearly readable",
    "documentation_adequate": true
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt — Focused verification of findings & interventions
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for robotic-assisted surgical procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- Use video position to seek to verify findings

---

**FINDINGS TO VERIFY**

The following findings were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Surgical Findings:**
{lesion_claims}

**Interventions:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm the finding or explain what you observe instead

**Robotic action verification:**
- Was the robotic-assisted step actually performed and completed?
- Was the correct technique used (saw vs burr, cutting vs reaming)?
- Does the navigation display confirm the reported data (angles, depths)?
- Were boundary constraints maintained?

**Component verification:**
- Was the component actually inserted (trial or final)?
- Did it seat properly?
- Were assessment steps (ROM, alignment) actually performed?

**Safety finding verification:**
- Were reported boundary violations real or normal repositioning?
- Was reported tissue damage actual impingement or normal surgical handling?
- Was reported bleeding significant or normal oozing?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a finding is real but details are slightly off, INCLUDE it with corrected details
- Only REJECT if the finding genuinely does not exist

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
Generate CPT and ICD-10 codes appropriate to the specific robotic procedure observed.
- Only generate codes for VERIFIED findings and completed interventions
- Include laterality modifiers where applicable
- Include robotic-assistance modifier (-XE or relevant modifier) if supported by documentation

Common robotic orthopedic CPT codes:
- 27447: Total knee arthroplasty
- 27446: Unicompartmental knee arthroplasty
- 27130: Total hip arthroplasty
- S2900: Surgical techniques requiring use of robotic surgical system (add-on)

Common robotic soft-tissue CPT codes:
- 55866: Laparoscopic radical prostatectomy (robotic-assisted)
- 58570-58573: Laparoscopic hysterectomy codes
- S2900: Robotic surgical system add-on

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "distal_femur",
      "classification": "bone_preparation_complete",
      "location": "anterior_cut",
      "navigation_data": "Cut angle 5.2 degrees (planned 5.0)",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "robotic_bone_cut",
      "details": "Robotic-assisted anterior femoral cut completed within planned boundaries",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "No boundary violations during robotic execution",
    "Soft tissue preserved — no impingement observed",
    "Registration verified without errors"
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
    "cpt_codes": [{{"code": "27447", "description": "Total knee arthroplasty", "justification": "Robotic-assisted TKA performed with all cuts completed and final components implanted"}}],
    "icd10_codes": [{{"code": "M17.11", "description": "Primary osteoarthritis, right knee", "justification": "Osteoarthritic changes observed on bone surfaces during preparation"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt — Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a robotic-assisted surgical procedure.

**VIDEO:** {video_duration_formatted}

**VERIFIED FINDINGS:**
{verified_findings}

**QUALITY METRICS:**
{quality_metrics}

**OBSERVATIONS FROM ANALYSIS:**
{tier_summary}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, robotic platform, registration, surgical steps performed, component details, outcome
- Be specific about techniques (e.g., "robotic-assisted distal femoral and proximal tibial cuts" not just "bone cuts")
- Include robotic-specific quality data (registration accuracy, boundary compliance, planned vs actual)
- Include perioperative data (procedure time, EBL, tourniquet time if applicable)
- Keep it concise but thorough — this should read like an operative note

**ROBOTIC-SPECIFIC DOCUMENTATION:**
The summary MUST include:
1. Robotic platform used (if identifiable)
2. Registration performed and verified
3. Boundary compliance during robotic-assisted steps
4. Planned vs actual alignment data if available

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Robotic-assisted right total knee arthroplasty was performed using the Mako platform with the patient supine and tourniquet on the upper thigh. CT-to-patient registration was completed and verified with all checkpoints within acceptable tolerance. The preoperative plan was reviewed and confirmed. Robotic-assisted bone preparation included distal femoral cuts (anterior, posterior, distal, chamfer) and proximal tibial cut, all within planned boundaries per navigation display. Trial components were inserted with satisfactory alignment and range of motion from 0 to 130 degrees of flexion with stable varus/valgus testing. Final cemented components were implanted with good seating confirmed. Estimated blood loss was minimal with a tourniquet time of approximately 55 minutes. No boundary violations or complications were observed."

**BAD EXAMPLE:**
"Robotic knee surgery performed. Cuts made. Components placed."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a robotic-assisted surgical procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations — phase, view source, instruments, positioning
- Deep (60s windows): Detailed robotic observations, boundary status, navigation data, anatomy
- Short (5min windows): Aggregated trends, phase progression, robotic system state
- Long (15min windows): Comprehensive summaries with findings, interventions, components, billing

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Track robotic actions separately (R1, R2, ...) — robotic-assisted steps with navigation data
- Include component tracking (trial and final components observed)
- Include registration/planning observations
- Include phase completeness tracking
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "distal_femur",
      "description": "Distal femoral bone preparation completed with robotic saw",
      "classification": "bone_preparation_complete",
      "location": "anterior_and_distal_cuts",
      "navigation_data": "All cuts within 1 degree of plan",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "robotic_actions": [
    {{
      "id": "R1",
      "action": "femoral_anterior_cut",
      "description": "Robotic-assisted anterior femoral cut",
      "boundary_status": "within_bounds",
      "navigation_data": "Cut angle 5.1 degrees (planned 5.0)",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "robotic_bone_preparation",
      "details": "Robotic-assisted distal femoral cuts with saw",
      "instruments_used": ["robotic_saw"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "components_observed": [
    {{
      "type": "trial",
      "description": "Femoral trial component",
      "size_if_visible": null,
      "timestamp": "MM:SS",
      "tier_sources": ["deep_8"]
    }}
  ],
  "registration_planning": {{
    "registration_performed": true,
    "registration_verified": true,
    "plan_adjustments": null,
    "boundary_constraints_visible": true
  }},
  "negative_findings": [
    "No boundary violations observed during robotic execution",
    "Soft tissue preserved — no impingement",
    "Registration verified without errors"
  ],
  "phase_completeness": {{
    "positioning_setup": true,
    "docking": true,
    "registration_verification": true,
    "plan_review": true,
    "robotic_execution": true,
    "trial_assessment": true,
    "final_implantation": true,
    "closure_undocking": false
  }},
  "positioning": {{
    "patient_position": "supine",
    "robotic_arm_config": "single arm, medial approach",
    "tracking_arrays": "femoral and tibial bone pin arrays",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "procedure_time_estimate": "90 minutes",
    "ebl_estimate": "minimal",
    "tourniquet_time": "55 minutes",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "instruments_detected": ["robotic_saw", "robotic_burr", "retractor", "suction", "probe"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "27447", "description": "Total knee arthroplasty", "justification": "string"}}],
    "icd10_codes": [{{"code": "M17.11", "description": "Primary osteoarthritis, right knee", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported boundary violation, Long_1 reported within bounds", "resolution": "Classified as within bounds per Long tier (more context — likely normal repositioning)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated robotic-assisted surgical procedure report against the actual video.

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

For EACH robotic action (R1, R2, ...):
1. Seek to the reported timestamp range
2. Observe whether the robotic-assisted step actually completes
3. Verify navigation data if visible on screen
4. Check boundary compliance claims

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. Verify — remember: robotic arm movement is NOT intervention completion

**COMPONENT VERIFICATION:**
- Were trial components actually inserted and assessed?
- Were final components actually implanted?
- Were ROM checks and alignment verification actually performed?

**REGISTRATION VERIFICATION:**
- Was CT-to-patient registration actually performed?
- Were verification checkpoints actually passed?
- Were any re-registration events observed?

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant observations NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "distal_femur",
      "description": "Bone preparation confirmed",
      "classification": "bone_preparation_complete",
      "location": "anterior_cut",
      "navigation_data": "Cut angle confirmed on navigation display",
      "timestamp": "MM:SS",
      "verification_note": "Clear cut surface visible with navigation overlay showing planned vs actual"
    }}
  ],
  "verified_robotic_actions": [
    {{
      "id": "R1",
      "verified": true,
      "action": "femoral_anterior_cut",
      "boundary_status": "within_bounds",
      "navigation_data": "Cut angle within tolerance",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Robotic saw engaging bone within boundary overlay"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "robotic_bone_preparation",
      "details": "Robotic-assisted femoral cut confirmed",
      "instruments_used": ["robotic_saw"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Saw engaging bone and cut completing observed"
    }}
  ],
  "verified_components": [
    {{
      "type": "trial",
      "description": "Femoral trial component inserted",
      "verified": true,
      "timestamp": "MM:SS",
      "verification_note": "Trial component clearly seen being placed and assessed"
    }}
  ],
  "verified_negative_findings": [
    "No boundary violations — confirmed all cuts within planned overlay",
    "Soft tissue preserved — no impingement during robotic execution"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "soft_tissue",
      "description": "Mild oozing from lateral soft tissue requiring additional cautery",
      "location": "lateral_retinaculum",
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
    "positioning_setup": {{"observed": true, "confidence": "high"}},
    "docking": {{"observed": true, "confidence": "medium"}},
    "registration_verification": {{"observed": true, "confidence": "high"}},
    "plan_review": {{"observed": true, "confidence": "high"}},
    "robotic_execution": {{"observed": true, "confidence": "high"}},
    "trial_assessment": {{"observed": true, "confidence": "high"}},
    "final_implantation": {{"observed": true, "confidence": "medium"}},
    "closure_undocking": {{"observed": false, "confidence": "low"}}
  }},
  "positioning": {{
    "patient_position": "supine",
    "robotic_arm_config": "single arm",
    "tracking_arrays": "femoral and tibial",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "procedure_time_estimate": "90 minutes",
    "ebl_estimate": "minimal",
    "tourniquet_time": "55 minutes",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "27447", "description": "Total knee arthroplasty", "justification": "Verified robotic-assisted TKA with all cuts and final components"}}],
    "icd10_codes": [{{"code": "M17.11", "description": "Primary osteoarthritis, right knee", "justification": "Osteoarthritic changes confirmed on bone surfaces"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a robotic-assisted surgical procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, robotic platform, registration, key surgical steps, component details, outcome
- Be specific about techniques (e.g., "robotic-assisted distal femoral and proximal tibial cuts" not just "bone work")
- Include robotic-specific quality data (registration, boundary compliance, planned vs actual)
- Include perioperative data (procedure time, EBL, tourniquet time if applicable)
- Keep it concise but thorough — this should read like an operative note

**ROBOTIC-SPECIFIC DOCUMENTATION:**
The summary MUST include:
1. Robotic platform used (if identifiable)
2. Registration and verification status
3. Boundary compliance during execution
4. Key alignment/measurement data from navigation if available

**CRITICAL: Trust the verified findings data.** Do not infer or assume interventions not listed.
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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (e.g., robotic-assisted TKA, robotic-assisted THA, robotic prostatectomy)"},
        "robotic_platform": {"type": "STRING", "description": "Robotic platform identified (Mako, da Vinci, ROSA, unknown)"},
        "operative_side_and_region": {"type": "STRING", "description": "Side and anatomical region (e.g., right knee, left hip, pelvis)"},
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "robotic_mode": {"type": "STRING", "description": "Active robotic, manual, idle, or registration"},
                },
                "required": ["phase_name", "start_time", "end_time"],
            },
        },
        "findings": {
            "type": "ARRAY",
            "description": "All surgical findings with detailed description",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Finding ID (F1, F2, etc.)"},
                    "structure": {"type": "STRING", "description": "Anatomical structure"},
                    "description": {"type": "STRING", "description": "Detailed finding description"},
                    "location": {"type": "STRING", "description": "Specific anatomical location"},
                    "classification": {
                        "type": "OBJECT",
                        "description": "Finding classification details",
                        "properties": {
                            "type": {"type": "STRING", "description": "e.g., bone_preparation, tissue_handling, component_placement"},
                            "grade": {"type": "STRING", "description": "Severity or quality grade if applicable"},
                        },
                    },
                    "navigation_data": {"type": "STRING", "description": "Planned vs actual data if visible"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },
        "robotic_actions": {
            "type": "ARRAY",
            "description": "Robotic-assisted steps with navigation data",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Robotic action ID (R1, R2, etc.)"},
                    "action": {"type": "STRING"},
                    "description": {"type": "STRING"},
                    "boundary_status": {"type": "STRING"},
                    "navigation_data": {"type": "STRING"},
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["action", "description"],
            },
        },
        "negative_findings": {
            "type": "ARRAY",
            "description": "Normal observations — no violations, tissue preserved, etc.",
            "items": {"type": "STRING"},
        },
        "techniques_performed": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Intervention ID (I1, I2, etc.)"},
                    "name": {"type": "STRING"},
                    "finding_id": {"type": "STRING", "description": "Links to finding (F1, F2, etc.)"},
                    "location": {"type": "STRING"},
                    "details": {"type": "STRING"},
                    "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["name"],
            },
        },
        "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
        "components_implants": {
            "type": "ARRAY",
            "description": "Trial and final components/implants observed",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "type": {"type": "STRING", "description": "trial or final"},
                    "description": {"type": "STRING"},
                    "size_if_visible": {"type": "STRING"},
                    "manufacturer": {"type": "STRING"},
                },
                "required": ["description"],
            },
        },
        "registration_planning": {
            "type": "OBJECT",
            "description": "Registration and planning observations",
            "properties": {
                "registration_performed": {"type": "BOOLEAN"},
                "registration_verified": {"type": "BOOLEAN"},
                "plan_adjustments": {"type": "STRING"},
                "boundary_constraints_visible": {"type": "BOOLEAN"},
            },
        },
        "robotic_quality_metrics": {
            "type": "OBJECT",
            "description": "Robotic system quality assessment",
            "properties": {
                "registration_accuracy": {"type": "STRING"},
                "boundary_compliance": {"type": "STRING"},
                "planned_vs_actual": {"type": "STRING"},
                "system_reliability": {"type": "STRING"},
            },
        },
        "phase_completeness": {
            "type": "OBJECT",
            "description": "Which procedural phases were observed",
            "properties": {
                "positioning_setup": {"type": "BOOLEAN"},
                "docking": {"type": "BOOLEAN"},
                "registration_verification": {"type": "BOOLEAN"},
                "plan_review": {"type": "BOOLEAN"},
                "robotic_execution": {"type": "BOOLEAN"},
                "trial_assessment": {"type": "BOOLEAN"},
                "final_implantation": {"type": "BOOLEAN"},
                "closure_undocking": {"type": "BOOLEAN"},
            },
        },
        "positioning": {
            "type": "OBJECT",
            "description": "Patient and robotic positioning/setup",
            "properties": {
                "patient_position": {"type": "STRING"},
                "robotic_arm_config": {"type": "STRING"},
                "tracking_arrays": {"type": "STRING"},
                "tourniquet": {"type": "STRING"},
            },
        },
        "perioperative": {
            "type": "OBJECT",
            "description": "Perioperative data estimates",
            "properties": {
                "procedure_time": {"type": "STRING"},
                "ebl_estimate": {"type": "STRING"},
                "tourniquet_time": {"type": "STRING"},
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
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the robotic-assisted procedure suitable for operative report"},
        "operative_attestation": {"type": "STRING", "description": "Placeholder for surgeon-customizable attestation language"},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},
        "estimated_blood_loss": {"type": "STRING"},
        "tourniquet_time": {"type": "STRING"},
    },
    "required": [
        "procedure_type",
        "robotic_platform",
        "operative_side_and_region",
        "findings",
        "negative_findings",
        "robotic_quality_metrics",
        "billing_codes",
        "procedure_summary",
    ],
}
