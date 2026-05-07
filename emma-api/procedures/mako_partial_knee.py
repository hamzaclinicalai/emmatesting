"""
Mako Robotic-Assisted Partial Knee Replacement (Unicompartmental Knee Arthroplasty) Configuration

Supports: Mako robotic-assisted medial UKA, lateral UKA (unicompartmental knee arthroplasty).

Key quality metrics:
- Registration accuracy (RMS error, checkpoint verification)
- Haptic boundary compliance (no violations)
- ACL integrity confirmation (mandatory for UKA candidacy)
- MCL preservation (critical during medial UKA)
- Gap balancing (flexion/extension gaps, medial-lateral balance)
- Component position vs CT plan
- Alignment preservation (UKA preserves native alignment, does NOT target neutral mechanical axis)
"""

PROCEDURE_NAME = "Mako Robotic-Assisted Partial Knee Replacement"

PROCEDURE_CONTEXT = "[PROCEDURE: Mako robotic-assisted unicompartmental knee arthroplasty (partial knee replacement)]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live Mako robotic-assisted partial knee replacement (unicompartmental knee arthroplasty).

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (positioning/draping, exposure, array placement, registration, CT plan review, ligament assessment, robotic bone preparation, trialing, final implantation, cement technique, closure)
2. Anatomical structures visible (medial femoral condyle, medial tibial plateau, lateral femoral condyle, lateral tibial plateau, ACL, PCL, MCL, LCL, meniscus, patellofemoral joint)
3. Instruments/equipment visible (Mako robotic arm, saw blade, retractors, arrays/trackers, registration probe, osteotomes, trial components, cement gun)
4. Mako-specific elements: navigation display, haptic boundary feedback, bone surface painting, array positions
5. Any safety concerns (MCL stretch/injury, haptic boundary violation, excessive bleeding, fracture)

Note: Irrigation fluid, cautery smoke, and instrument repositioning are normal — not safety concerns.
Note: List instruments you see, but do not infer that a step completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing Mako robotic-assisted partial knee replacement video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Operative Phase & Anatomy:**
- Phase: exposure, array placement, registration, CT plan review, ligament assessment, femoral bone preparation, tibial bone preparation, trialing, final implantation, cementation, closure
- Compartment focus: medial (MFC + medial tibial plateau) or lateral (LFC + lateral tibial plateau)
- Structures visualized: femoral condyle, tibial plateau, ACL, PCL, MCL, meniscus, patellofemoral joint, opposite compartment

**Registration & Navigation (if applicable):**
- Bone surface painting: femoral and/or tibial, number of points collected
- Checkpoint verification: pass/fail
- RMS error: acceptable or high
- Array/tracker status: femoral array, tibial array, stable/loose

**Robotic Bone Preparation (if applicable):**
- Which bone: femur or tibia
- Haptic boundary status: within bounds, approaching boundary, violation
- Navigation display: planned vs actual resection, cut depth
- Saw engagement with bone, resection progress
- MCL status during medial UKA (retractor protection, tension assessment)

**Ligament Assessment (CRITICAL for UKA):**
- ACL: intact (mandatory for UKA candidacy) — confirm visual inspection or probing
- MCL: intact, protected during exposure and bone preparation
- PCL: status if visualized
- Opposite compartment: condition of cartilage surfaces (must be relatively healthy)
- Patellofemoral compartment: degree of disease if visualized

**Trial/Final Components (if applicable):**
- Femoral component: size, seating, position
- Tibial baseplate: size, position
- Tibial insert/bearing: type (fixed vs mobile), thickness
- Gap assessment: flexion gap, extension gap, balance
- Range of motion check: flexion, extension, stability

**Instrument visibility vs step completion:**
An instrument appearing in the field is NOT the same as a step being performed.
You must witness the step actually complete to document it.

**Important:**
- safety_flags = clinical concerns ONLY (MCL injury, haptic violation, fracture, excessive bleeding, component malposition) — NEVER video artifacts
- Irrigation, cautery smoke, repositioning are normal, not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a Mako robotic-assisted partial knee replacement.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phases completed so far
- Registration status (if performed): bone painting complete, checkpoints verified, RMS error
- Bone preparation progress (femoral and tibial cuts)
- Ligament assessment findings (ACL integrity, MCL preservation, opposite compartment status)
- Component trialing results (sizes, gaps, ROM)
- Running list of confirmed observations

**Procedure Phase Tracking:**
Track which major phases have been completed:
- Patient positioning and draping
- Surgical exposure (medial parapatellar or other approach)
- Array placement (femoral and tibial trackers)
- Bone registration (surface painting, checkpoint verification)
- CT plan review and adjustment
- Intraoperative ligament assessment (ACL, MCL, opposite compartment, PF joint)
- Femoral bone preparation (robotic-assisted)
- Tibial bone preparation (robotic-assisted)
- Trial component placement and gap assessment
- Final component implantation
- Cement technique and final assessment
- Wound closure

**Important:** Only include steps that were directly observed being performed. If sources mention an instrument but don't show the step completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a Mako robotic-assisted partial knee replacement.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** — assign IDs (F1, F2), include compartment condition, ligament status, cartilage grades, timestamps
2. **Procedure Steps** — assign IDs (I1, I2), include registration data, bone preparation details, component information
3. **Ligament Assessment** — ACL integrity (mandatory), MCL preservation status, opposite compartment and PF joint condition
4. **Component Details** — sizes, positions, gap measurements, bearing type/thickness

**Registration Documentation:**
- Femoral and tibial bone surface painting: completed, point count
- Checkpoint verification: pass/fail
- RMS error value
- Any re-registration required

**Robotic Bone Preparation Documentation:**
- Femoral cuts: completed within haptic boundaries, any boundary events
- Tibial cuts: completed within haptic boundaries, any boundary events
- Planned vs actual resection comparison (if visible on navigation display)

**Trial Assessment Documentation:**
- Femoral component size and seating
- Tibial baseplate size
- Insert/bearing type and thickness
- Flexion gap measurement
- Extension gap measurement
- Medial-lateral balance
- Range of motion: terminal flexion, full extension, any flexion contracture
- Stability assessment: varus/valgus stress

**UKA-Specific Safety Documentation:**
- MCL preservation confirmed (medial UKA) or LCL preservation (lateral UKA)
- ACL integrity confirmed intraoperatively
- Opposite compartment cartilage condition (must be acceptable for UKA)
- Patellofemoral compartment status
- No tibial plateau fracture
- No component overhang or impingement
- Alignment: preserving native alignment (NOT targeting neutral mechanical axis)

**Critical requirements:**
- Only include steps that were directly observed being completed
- safety_flags = clinical events ONLY (MCL injury, haptic violation, fracture, bleeding, malposition) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 27446 (unicompartmental knee arthroplasty), S2900 (surgical robotic procedure add-on)
- ICD-10: M17.11/M17.12 (primary unilateral OA), M17.31/M17.32 (unilateral post-traumatic OA)
- Each code's justification should cite specific observations
- Include laterality modifiers"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive Mako robotic-assisted partial knee replacement procedure summary.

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

1. **Procedure type** — Mako robotic-assisted unicompartmental knee arthroplasty (medial or lateral)
2. **Patient positioning and exposure** — position, approach (medial parapatellar, limited)
3. **Registration** — bone surface painting, checkpoint verification, RMS error, array stability
4. **CT plan** — planned component positions, planned resection, any plan adjustments
5. **Ligament assessment:**
   - ACL: integrity confirmed (mandatory for UKA)
   - MCL: preservation status during medial UKA
   - PCL: status if assessed
   - Opposite compartment: cartilage condition
   - Patellofemoral compartment: degree of disease
6. **Robotic bone preparation:**
   - Femoral preparation: haptic boundary compliance, resection completeness
   - Tibial preparation: haptic boundary compliance, resection completeness
   - Any haptic boundary events or violations
7. **Trialing:**
   - Component sizes (femoral, tibial baseplate, insert)
   - Gap assessment (flexion gap, extension gap)
   - Range of motion, stability
   - Bearing type (fixed vs mobile)
8. **Final implantation:**
   - Component sizes, cemented vs press-fit
   - Cement technique
   - Final gap assessment and ROM
9. **All instruments, implants, and robotic components** used
10. **Safety and complications** — MCL status, haptic compliance, no fracture, alignment
11. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- CPT 27446: Arthroplasty, knee, condyle and plateau; medial OR lateral compartment
- S2900: Surgical techniques requiring use of robotic surgical system (add-on)
- ICD-10 M17.11/M17.12: Unilateral primary osteoarthritis, right/left knee
- ICD-10 M17.31/M17.32: Unilateral post-traumatic osteoarthritis, right/left knee
- Include laterality modifiers where applicable
- Each code should have justification citing specific observations

Write the procedure_summary as a flowing clinical narrative suitable for the medical record, NOT a concatenation of segment summaries.

Respond in JSON format matching the schema."""

# ============================================================================
# JSON Schema Instructions
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (registration, bone prep, trialing, etc.)
  "anatomical_location": string,      // Compartment: medial, lateral, patellofemoral
  "structures_visualized": [string],  // Structures seen in this window (MFC, tibial plateau, ACL, MCL, etc.)
  "positioning_setup": string,        // Patient positioning if visible (supine, leg position, tourniquet) or null
  "mako_specific": string,            // Navigation display, haptic feedback, registration activity, or null
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string]            // ONLY clinical concerns — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Compartment: medial, lateral, patellofemoral
  "operative_phase": string,          // exposure, registration, plan_review, ligament_assessment, femoral_prep, tibial_prep, trialing, final_implantation, cementation, closure
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER video quality
  "brief_event": string,              // 3-5 word summary for timeline
  "registration_detail": {            // Include only during registration phase
    "activity": string,               // bone_painting_femur, bone_painting_tibia, checkpoint_verification, plan_review
    "points_collected": string,       // Approximate number if visible
    "rms_error": string,              // If visible on display
    "checkpoint_status": string,      // pass, fail, not_yet
    "notes": string
  },
  "robotic_preparation_detail": {     // Include only during bone preparation
    "bone": string,                   // femur, tibia
    "haptic_status": string,          // within_bounds, approaching_boundary, violation
    "resection_progress": string,     // starting, partial, near_complete, complete
    "navigation_display": string,     // Description of planned vs actual if visible
    "notes": string
  },
  "ligament_assessment": {            // Include when ligaments assessed
    "acl_status": string,             // intact, partial_tear, complete_tear, not_assessed
    "mcl_status": string,             // intact, stretched, injured, not_assessed
    "pcl_status": string,             // intact, not_assessed
    "opposite_compartment": string,   // healthy, mild_disease, moderate_disease, severe_disease, not_assessed
    "patellofemoral": string,         // healthy, mild_disease, moderate_disease, severe_disease, not_assessed
    "notes": string
  },
  "component_detail": {               // Include during trialing or final implantation
    "phase": string,                  // trial, final
    "femoral_size": string,           // Size if visible/mentioned
    "tibial_baseplate_size": string,
    "insert_type": string,            // fixed_bearing, mobile_bearing
    "insert_thickness": string,       // Thickness in mm if visible
    "flexion_gap": string,            // Measurement or qualitative (tight, balanced, loose)
    "extension_gap": string,
    "rom_flexion": string,            // Degrees if visible
    "rom_extension": string,
    "stability": string,              // stable, lax, tight
    "notes": string
  },
  "negative_findings": [string],      // Structures examined and found normal/intact
  "diagnostic_vs_intervention": string // "diagnostic", "intervention", or "transition"
}"""

SHORT_TERM_JSON_SCHEMA = """Given the deep thought analyses from the last ~5 minutes, produce ONLY valid JSON with:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "anatomical_location": string,           // Regions covered
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER video quality
  "phases_completed": [string],            // Operative phases completed in this window
  "registration_status": string,           // Summary of registration progress/results
  "bone_preparation_status": string,       // Summary of femoral/tibial preparation progress
  "cumulative_negative_findings": [string] // Running list of structures confirmed normal/intact
}"""

LONG_TERM_JSON_SCHEMA = """Given the analyses from this segment, produce ONLY valid JSON with:
{
  "segment_analysis": string,         // Comprehensive summary; <= 300 words
  "primary_activity": string,         // Couple sentences summarizing key activities
  "anatomical_location": string,      // Regions covered
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                     // F1, F2, etc.
    "structure": string,              // ACL, MCL, medial_femoral_condyle, medial_tibial_plateau, cartilage, meniscus, etc.
    "description": string,            // Detailed finding description
    "classification": string,         // Condition, grade, status
    "location": string,               // Specific anatomical location
    "timestamp": string
  }],
  "procedure_steps": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc. or null
    "step": string,                   // registration, femoral_prep, tibial_prep, trialing, implantation, cementation, etc.
    "details": string,                // Specifics: registration data, component sizes, gap measurements
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "negative_findings": [string],      // Structures examined and found normal
  "registration_data": {
    "femoral_painting_complete": boolean,
    "tibial_painting_complete": boolean,
    "checkpoint_verified": boolean,
    "rms_error": string,
    "re_registration_needed": boolean
  },
  "component_data": {
    "femoral_component_size": string,
    "tibial_baseplate_size": string,
    "insert_type": string,            // fixed_bearing or mobile_bearing
    "insert_thickness": string,
    "cemented": boolean,
    "flexion_gap": string,
    "extension_gap": string,
    "rom_flexion": string,
    "rom_extension": string,
    "stability": string
  },
  "ligament_assessment": {
    "acl_intact": boolean,
    "mcl_intact": boolean,
    "pcl_status": string,
    "opposite_compartment_status": string,
    "patellofemoral_status": string
  },
  "phase_completeness": {
    "positioning_draping": boolean,
    "exposure": boolean,
    "array_placement": boolean,
    "registration": boolean,
    "ct_plan_review": boolean,
    "ligament_assessment": boolean,
    "femoral_preparation": boolean,
    "tibial_preparation": boolean,
    "trialing": boolean,
    "final_implantation": boolean,
    "cementation": boolean,
    "closure": boolean
  },
  "safety_checklist": {
    "acl_integrity_confirmed": boolean,
    "acl_integrity_justification": string,
    "mcl_preserved": boolean,
    "mcl_preserved_justification": string,
    "haptic_boundaries_maintained": boolean,
    "haptic_boundaries_justification": string,
    "no_tibial_fracture": boolean,
    "no_component_overhang": boolean,
    "alignment_preserved": boolean,
    "alignment_notes": string
  },
  "positioning": string,              // Patient positioning description
  "tourniquet_time_estimate": string,  // Estimated tourniquet time
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

# Note: Variable named MULTIPASS_LESION_PROMPT for compatibility with ltsm_analyze.py
# but content is UKA finding verification (compartment condition, ligament status, cartilage grades, etc.)
MULTIPASS_LESION_PROMPT = """You are verifying findings detected during Mako robotic-assisted partial knee replacement video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this a TRUE FINDING? A real anatomical or pathological observation confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**FINDING VERIFICATION CRITERIA:**

**Compartment Condition (Affected):**
- Medial UKA: medial femoral condyle and medial tibial plateau cartilage condition
- Lateral UKA: lateral femoral condyle and lateral tibial plateau cartilage condition
- Grade the articular cartilage damage (Outerbridge or ICRS)
- Confirm bone-on-bone vs partial-thickness disease
- Meniscus status in affected compartment (typically degenerative, resected during procedure)

**ACL Integrity (CRITICAL — mandatory for UKA):**
- ACL must be intact for UKA candidacy
- Confirm visual inspection or probing showing intact ACL with normal tension
- If ACL appears deficient, this is a critical finding that may contraindicate UKA

**MCL Preservation (CRITICAL for medial UKA):**
- MCL must be preserved throughout the procedure
- Any MCL stretch, thinning, or injury is a significant finding
- Retractor placement and tension on MCL should be noted

**Opposite Compartment:**
- Must be relatively healthy for UKA candidacy
- Document cartilage condition (should be acceptable — no bone-on-bone)
- Confirm direct visualization if reported

**Patellofemoral Compartment:**
- Assess for significant disease
- Mild PF changes are acceptable; severe PF disease may affect outcomes
- Document grade if visualized

**NEGATIVE FINDINGS (CRITICAL):**
For structures assessed and found acceptable, explicitly document:
- "ACL intact — normal tension and fiber pattern confirmed"
- "MCL preserved — no injury or stretch observed"
- "Lateral compartment (opposite) — cartilage surfaces acceptable, no bone-on-bone"
- "Patellofemoral joint — mild changes only, acceptable for UKA"

**BE CONSERVATIVE:** If unsure whether something is a true finding vs normal variant or artifact, err on the side of NOT including it.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "medial_femoral_condyle",
      "classification": "outerbridge_IV_bone_on_bone",
      "location": "medial_compartment",
      "details": "Full-thickness cartilage loss with exposed subchondral bone on medial femoral condyle",
      "outerbridge_grade": "IV",
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Clear exposed bone visible with eburnation"
    }}
  ],
  "negative_findings": [
    "ACL intact — normal tension and fiber pattern confirmed on visual inspection",
    "MCL preserved — no injury or stretch observed during procedure",
    "Lateral compartment cartilage — acceptable, no significant disease",
    "Patellofemoral joint — mild changes only, acceptable for UKA"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal irrigation artifact, not a true finding"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying procedure step detections from tier analysis of a Mako robotic-assisted partial knee replacement video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the procedure steps listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING MAKO UKA PROCEDURE STEPS**

Mako robotic-assisted UKA procedure steps include:

**Registration:**
Bone surface painting with registration probe — the surgeon moves the probe across femoral and tibial bone surfaces while the system collects surface points. You see the probe touching bone surfaces in a sweeping pattern. Checkpoint verification follows — the surgeon places the probe at specific landmarks and the system confirms accuracy.

**CT Plan Review:**
The surgeon reviews the pre-operative CT-based plan on the Mako display. You may see the navigation screen showing planned component positions, alignment, and resection volumes. Any plan adjustments are made before bone preparation.

**Ligament Assessment:**
ACL integrity confirmed by direct visualization or probing. MCL assessed for integrity. Opposite compartment cartilage surfaces inspected. Patellofemoral joint assessed.

**Robotic Femoral Preparation:**
The robotic arm with mounted saw prepares the femoral condyle within haptic boundaries. You see the saw engaging bone with the robotic arm constraining the cutting plane. The navigation display shows planned vs actual resection. The haptic system prevents cutting outside the planned volume.

**Robotic Tibial Preparation:**
Similar to femoral preparation but on the tibial plateau. Retractors protect the MCL (medial UKA). The saw prepares the tibial surface within haptic boundaries.

**Trial Component Placement:**
Trial femoral component, tibial baseplate, and insert/bearing are placed. Gap assessment (flexion and extension gaps) performed. Range of motion checked. Stability tested with varus/valgus stress. Adjustments to component size or insert thickness if needed.

**Final Component Implantation:**
Final components placed (cemented or press-fit). Cement mixing and application technique if cemented. Excess cement removal. Final gap and ROM assessment.

**CRITICAL DISTINCTION:**
- Instrument positioning/preparation is NOT the same as step completion
- Registration probe being in the field is NOT the same as registration being complete
- Only document steps where the action ACTUALLY COMPLETES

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
      "technique": "robotic_femoral_preparation",
      "details": "Mako robotic-assisted femoral condyle preparation within haptic boundaries, no boundary violations",
      "instruments_used": ["mako_robotic_arm", "saw_blade", "retractor"],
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a Mako robotic-assisted partial knee replacement video to assess procedure completeness, safety compliance, and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess phase completeness, UKA-specific safety, registration quality, and standard of care.

**1. Phase Completeness (Standard of Care for Mako UKA):**
A complete Mako robotic-assisted UKA should include:
- Patient positioning and draping
- Surgical exposure (medial parapatellar, limited incision)
- Array placement (femoral and tibial trackers secured)
- Bone registration (surface painting, checkpoint verification, acceptable RMS error)
- CT plan review (planned component position, alignment, resection volume)
- Intraoperative ligament assessment (ACL intact, MCL intact, opposite compartment acceptable, PF joint assessed)
- Femoral bone preparation (robotic-assisted, within haptic boundaries)
- Tibial bone preparation (robotic-assisted, within haptic boundaries)
- Trial component placement and gap assessment (flexion/extension gaps, ROM, stability)
- Final component implantation (cemented or press-fit)
- Cement technique and final assessment
- Wound closure

For each phase, indicate: completed (true/false) and confidence level.

**2. UKA-Specific Safety Verification (CRITICAL):**
- ACL integrity confirmed intraoperatively? (mandatory for UKA candidacy)
- MCL preserved throughout procedure? (critical for medial UKA)
- Haptic boundary compliance? (no violations during bone preparation)
- No tibial plateau fracture? (risk during tibial preparation)
- No component overhang or impingement?
- Bearing stability? (especially mobile bearing designs)
- Alignment: native alignment preserved? (UKA does NOT aim for neutral mechanical axis like TKA)
- Opposite compartment confirmed acceptable? (significant disease would contraindicate UKA)

**3. Registration Quality:**
- Bone surface painting: adequate point collection?
- Checkpoint verification: passed?
- RMS error: acceptable (<1mm ideal)?
- Array stability throughout procedure?
- Any re-registration required?

**4. Positioning and Setup:**
- Patient position (supine)
- Extremity positioning (leg holder, foot of table, bump under hip)
- Tourniquet presence and location
- Approach (medial parapatellar, limited)

**5. Perioperative Data:**
- Tourniquet time estimation from procedure timestamps
- EBL estimation from visual assessment
- Cement technique quality (if cemented)
- Component data (sizes, insert thickness, bearing type)

**CRITICAL:** Only report what you actually observe. Do not assume phases were completed if not visible in the video.

Respond with JSON:
{{
  "phase_completeness": {{
    "positioning_draping": {{"completed": true, "confidence": "high"}},
    "exposure": {{"completed": true, "confidence": "high"}},
    "array_placement": {{"completed": true, "confidence": "high"}},
    "registration": {{"completed": true, "confidence": "high"}},
    "ct_plan_review": {{"completed": true, "confidence": "medium"}},
    "ligament_assessment": {{"completed": true, "confidence": "high"}},
    "femoral_preparation": {{"completed": true, "confidence": "high"}},
    "tibial_preparation": {{"completed": true, "confidence": "high"}},
    "trialing": {{"completed": true, "confidence": "high"}},
    "final_implantation": {{"completed": true, "confidence": "high"}},
    "cementation": {{"completed": true, "confidence": "high"}},
    "closure": {{"completed": true, "confidence": "medium"}}
  }},
  "safety_verification": {{
    "acl_integrity_confirmed": true,
    "acl_integrity_justification": "ACL visualized and probed — intact with normal tension",
    "mcl_preserved": true,
    "mcl_preserved_justification": "MCL protected with retractor throughout, no injury observed",
    "haptic_compliance": true,
    "haptic_compliance_justification": "All bone preparation within haptic boundaries, no violations",
    "no_tibial_fracture": true,
    "no_component_overhang": true,
    "bearing_stable": true,
    "alignment_preserved": true,
    "alignment_notes": "Native alignment preserved per UKA principles, not corrected to neutral mechanical axis",
    "opposite_compartment_acceptable": true,
    "opposite_compartment_justification": "Lateral compartment visualized — cartilage surfaces intact, no significant disease"
  }},
  "registration_quality": {{
    "femoral_painting_adequate": true,
    "tibial_painting_adequate": true,
    "checkpoint_passed": true,
    "rms_error": "0.8mm",
    "array_stable": true,
    "re_registration_needed": false
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg holder with foot of table dropped",
    "tourniquet": "present, upper thigh",
    "approach": "medial parapatellar, limited incision"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "60 minutes",
    "ebl_estimate": "minimal — 50-100mL",
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS"
  }},
  "component_data": {{
    "femoral_size": "size",
    "tibial_baseplate_size": "size",
    "insert_type": "fixed_bearing or mobile_bearing",
    "insert_thickness": "mm",
    "cemented": true
  }},
  "visualization_quality": {{
    "camera_quality": "adequate",
    "navigation_display_visible": true,
    "documentation_adequate": true
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt — Focused verification of findings & procedure steps
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for Mako robotic-assisted partial knee replacement documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- Use video position to seek to verify findings

---

**FINDINGS TO VERIFY**

The following findings were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Pathology/Anatomy Findings:**
{lesion_claims}

**Procedure Steps:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm the finding or explain what you observe instead

**Compartment condition verification:**
- Affected compartment: Confirm degree of cartilage disease (Outerbridge grade, bone-on-bone)
- Opposite compartment: Confirm acceptable condition (no significant disease)
- Patellofemoral: Confirm degree of involvement

**Ligament verification:**
- ACL: Confirm intact on direct visualization or probing (mandatory for UKA)
- MCL: Confirm preserved, no injury during medial UKA
- PCL: Status if assessed

**Registration verification:**
- Was bone surface painting observed (probe sweeping across bone surfaces)?
- Were checkpoints verified?
- Was RMS error shown on display?

**Bone preparation verification:**
- Was robotic arm with saw observed preparing bone?
- Were haptic boundaries maintained (no violations)?
- Were both femoral and tibial surfaces prepared?

**Component verification:**
- Were trial components placed?
- Was gap assessment performed?
- Were final components implanted?
- Was cement applied (if cemented)?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a finding is real but details are slightly off, INCLUDE it with corrected details
- Only REJECT if the finding genuinely does not exist

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE (Mako UKA):**
- CPT 27446: Arthroplasty, knee, condyle and plateau; medial OR lateral compartment
- S2900: Surgical techniques requiring use of robotic surgical system (add-on code)
- ICD-10 M17.11: Unilateral primary osteoarthritis, right knee
- ICD-10 M17.12: Unilateral primary osteoarthritis, left knee
- ICD-10 M17.31: Unilateral post-traumatic osteoarthritis, right knee
- ICD-10 M17.32: Unilateral post-traumatic osteoarthritis, left knee
- Laterality modifiers: -RT (right), -LT (left)

Only generate codes for VERIFIED findings and completed procedure steps.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "medial_femoral_condyle",
      "classification": "outerbridge_IV_bone_on_bone",
      "location": "medial_compartment",
      "outerbridge_grade": "IV",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "robotic_femoral_preparation",
      "details": "Mako robotic-assisted femoral preparation within haptic boundaries",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "ACL intact — normal tension and fiber pattern confirmed",
    "MCL preserved — no injury during procedure",
    "Lateral compartment — cartilage acceptable, no significant disease",
    "Patellofemoral joint — mild changes, acceptable for UKA"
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
    "cpt_codes": [
      {{"code": "27446", "description": "Arthroplasty, knee, condyle and plateau; medial OR lateral compartment", "justification": "Mako robotic-assisted medial unicompartmental knee arthroplasty completed with final component implantation confirmed"}},
      {{"code": "S2900", "description": "Surgical techniques requiring use of robotic surgical system", "justification": "Mako robotic system used for registration, haptic-guided bone preparation of femur and tibia"}}
    ],
    "icd10_codes": [
      {{"code": "M17.11", "description": "Unilateral primary osteoarthritis, right knee", "justification": "Medial compartment bone-on-bone osteoarthritis confirmed on intraoperative inspection"}}
    ]
  }}
}}"""

# ============================================================================
# Final Summary Prompt — Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a Mako robotic-assisted partial knee replacement.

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
- Include: positioning/setup, approach, registration quality, CT plan, ligament assessment, robotic bone preparation, trialing results, final implantation, cement technique, outcome
- Be specific about components (sizes, bearing type, insert thickness)
- Explicitly state ligament assessment results (ACL intact, MCL preserved, opposite compartment acceptable)
- Include registration data (checkpoint verified, RMS error)
- Include robotic-specific details (haptic boundary compliance, planned vs actual)
- Confirm alignment preservation (native alignment maintained, not corrected to neutral mechanical axis)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**UKA-SPECIFIC SAFETY CONFIRMATION:**
The summary MUST confirm:
1. ACL integrity verified intraoperatively
2. MCL preserved throughout (medial UKA)
3. Opposite compartment cartilage acceptable
4. Haptic boundary compliance maintained
5. No tibial plateau fracture
6. Native alignment preserved

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were assessed and found normal/acceptable.
This is a documentation requirement — absence of mention is NOT the same as normal.

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume steps that are not explicitly listed.

**GOOD EXAMPLE:**
"Mako robotic-assisted medial unicompartmental knee arthroplasty of the right knee was performed with the patient supine, tourniquet on the upper thigh, via a limited medial parapatellar approach. Femoral and tibial arrays were placed and bone surface registration was completed with checkpoint verification passing and RMS error of 0.7mm. The CT-based surgical plan was reviewed and accepted. Intraoperative assessment confirmed the ACL was intact with normal tension, the MCL was intact, the lateral compartment cartilage surfaces were acceptable with Outerbridge grade I changes only, and the patellofemoral joint showed mild grade II changes deemed acceptable for UKA. The medial compartment demonstrated Outerbridge grade IV changes with bone-on-bone articulation of the medial femoral condyle and medial tibial plateau. Robotic-assisted femoral and tibial bone preparation was performed within haptic boundaries with no boundary violations. Trial components (size 4 femoral, size 3 tibial baseplate, 9mm fixed-bearing insert) demonstrated balanced flexion and extension gaps with stable ROM from 0 to 130 degrees. Final cemented components were implanted with good cement technique and excess cement was carefully removed. Final assessment confirmed stable components, balanced gaps, full ROM, and preserved native alignment. Tourniquet time was approximately 55 minutes with estimated blood loss of 50-75mL."

**BAD EXAMPLE:**
"Mako partial knee done. Bone cuts made. Components placed. Patient did fine."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a Mako robotic-assisted partial knee replacement into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, structures visible, positioning, Mako-specific elements
- Deep (60s windows): Detailed phase analysis, registration data, robotic preparation, ligament assessment, component details
- Short (5min windows): Aggregated phase tracking, registration status, bone preparation progress
- Long (15min windows): Comprehensive summaries with findings, procedure steps, component data, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and procedure step IDs (I1, I2, ...)
- Include tier_sources for each finding/step (which tier(s) reported it)
- Explicitly list ALL negative findings (structures assessed and found normal/acceptable)
- Include phase completeness tracking
- Include UKA-specific safety verification
- Include registration quality data
- Include component data with sizes, gaps, bearing type
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "medial_femoral_condyle",
      "description": "Full-thickness cartilage loss with exposed subchondral bone",
      "classification": "outerbridge_IV_bone_on_bone",
      "location": "medial_compartment",
      "outerbridge_grade": "IV",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "procedure_steps": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "step": "robotic_femoral_preparation",
      "details": "Mako robotic-assisted femoral condyle preparation within haptic boundaries",
      "instruments_used": ["mako_robotic_arm", "saw_blade"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "ACL intact — normal tension and fiber pattern confirmed",
    "MCL preserved — no injury during procedure",
    "Lateral compartment — cartilage acceptable, no significant disease",
    "Patellofemoral joint — mild changes, acceptable for UKA"
  ],
  "registration_data": {{
    "femoral_painting_complete": true,
    "tibial_painting_complete": true,
    "checkpoint_verified": true,
    "rms_error": "0.7mm",
    "re_registration_needed": false,
    "tier_sources": ["deep_2", "long_1"]
  }},
  "component_data": {{
    "femoral_component_size": "4",
    "tibial_baseplate_size": "3",
    "insert_type": "fixed_bearing",
    "insert_thickness": "9mm",
    "cemented": true,
    "flexion_gap": "balanced",
    "extension_gap": "balanced",
    "rom_flexion": "130 degrees",
    "rom_extension": "0 degrees (full)",
    "stability": "stable to varus/valgus stress"
  }},
  "ligament_assessment": {{
    "acl_intact": true,
    "acl_assessment_method": "direct visualization and probing",
    "mcl_intact": true,
    "mcl_notes": "protected with retractor throughout, no injury",
    "pcl_status": "intact",
    "opposite_compartment_status": "acceptable — Outerbridge grade I changes only",
    "patellofemoral_status": "acceptable — mild grade II changes"
  }},
  "phase_completeness": {{
    "positioning_draping": true,
    "exposure": true,
    "array_placement": true,
    "registration": true,
    "ct_plan_review": true,
    "ligament_assessment": true,
    "femoral_preparation": true,
    "tibial_preparation": true,
    "trialing": true,
    "final_implantation": true,
    "cementation": true,
    "closure": true
  }},
  "safety_verification": {{
    "acl_integrity_confirmed": true,
    "mcl_preserved": true,
    "haptic_compliance": true,
    "no_tibial_fracture": true,
    "no_component_overhang": true,
    "alignment_preserved": true,
    "opposite_compartment_acceptable": true
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg holder",
    "tourniquet": "present, upper thigh",
    "approach": "medial parapatellar, limited incision"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "55 minutes",
    "ebl_estimate": "50-75mL",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "instruments_detected": ["mako_robotic_arm", "saw_blade", "registration_probe", "retractors", "osteotomes", "cement_gun"],
  "billing_codes": {{
    "cpt_codes": [
      {{"code": "27446", "description": "Arthroplasty, knee, condyle and plateau; medial OR lateral compartment", "justification": "string"}},
      {{"code": "S2900", "description": "Surgical techniques requiring use of robotic surgical system", "justification": "string"}}
    ],
    "icd10_codes": [{{"code": "M17.11", "description": "Unilateral primary osteoarthritis, right knee", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported Outerbridge III, Long_1 reported Outerbridge IV", "resolution": "Classified as Outerbridge IV per Long tier (more context, saw exposed bone)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated Mako robotic-assisted partial knee replacement report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. Either VERIFY (the finding exists) or REJECT (not seen / misidentified)
4. If verified but details need correction (e.g., Outerbridge III not IV), include corrected details

For EACH procedure step (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the step actually completes
3. Verify or reject — remember: instrument visibility is NOT step completion

**LIGAMENT VERIFICATION (CRITICAL):**
- ACL: Was it actually visualized and confirmed intact? Look for probe testing or direct visualization.
- MCL: Was it protected throughout? Any evidence of stretch or injury?
- Opposite compartment: Was it actually visualized? What was the cartilage condition?

**REGISTRATION VERIFICATION:**
- Was bone surface painting observed?
- Were checkpoints verified?
- Was the navigation display showing acceptable RMS error?

**ROBOTIC PREPARATION VERIFICATION:**
- Was the Mako robotic arm observed preparing bone?
- Were haptic boundaries maintained?
- Were both femoral and tibial surfaces prepared?

**COMPONENT VERIFICATION:**
- Were trial components placed?
- Was gap assessment performed?
- Were final components implanted?
- Was cement technique observed (if cemented)?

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
      "structure": "medial_femoral_condyle",
      "description": "Full-thickness cartilage loss confirmed",
      "classification": "outerbridge_IV_bone_on_bone",
      "location": "medial_compartment",
      "outerbridge_grade": "IV",
      "timestamp": "MM:SS",
      "verification_note": "Clear exposed subchondral bone visible at reported timestamp"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "robotic_femoral_preparation",
      "details": "Mako robotic-assisted femoral preparation confirmed within haptic boundaries",
      "instruments_used": ["mako_robotic_arm", "saw_blade"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Robotic arm with saw observed preparing femoral condyle"
    }}
  ],
  "verified_negative_findings": [
    "ACL intact — confirmed normal tension at 08:30",
    "MCL preserved — no injury observed, protected with retractor throughout",
    "Lateral compartment — acceptable cartilage surfaces confirmed at 09:00"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "medial_meniscus",
      "description": "Degenerative medial meniscus resected during exposure",
      "classification": "degenerative",
      "location": "medial_compartment",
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
  "registration_quality": {{
    "femoral_painting_adequate": true,
    "tibial_painting_adequate": true,
    "checkpoint_passed": true,
    "rms_error": "0.7mm",
    "array_stable": true
  }},
  "component_data": {{
    "femoral_size": "4",
    "tibial_baseplate_size": "3",
    "insert_type": "fixed_bearing",
    "insert_thickness": "9mm",
    "cemented": true,
    "flexion_gap": "balanced",
    "extension_gap": "balanced",
    "rom_flexion": "130 degrees",
    "rom_extension": "0 degrees",
    "stability": "stable"
  }},
  "safety_verification": {{
    "acl_integrity_confirmed": true,
    "acl_integrity_justification": "ACL visualized and probed at 08:30 — intact with normal tension",
    "mcl_preserved": true,
    "mcl_preserved_justification": "MCL protected with retractor, no injury observed",
    "haptic_compliance": true,
    "haptic_compliance_justification": "All cuts within haptic boundaries on navigation display",
    "no_tibial_fracture": true,
    "no_component_overhang": true,
    "alignment_preserved": true,
    "opposite_compartment_acceptable": true
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg holder",
    "tourniquet": "present, upper thigh",
    "approach": "medial parapatellar, limited"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "55 minutes",
    "ebl_estimate": "50-75mL",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "billing_codes": {{
    "cpt_codes": [
      {{"code": "27446", "description": "Arthroplasty, knee, condyle and plateau; medial OR lateral compartment", "justification": "Mako robotic-assisted medial UKA completed with verified final component implantation"}},
      {{"code": "S2900", "description": "Surgical techniques requiring use of robotic surgical system", "justification": "Mako robotic system used for registration, haptic-guided femoral and tibial bone preparation"}}
    ],
    "icd10_codes": [
      {{"code": "M17.11", "description": "Unilateral primary osteoarthritis, right knee", "justification": "Medial compartment bone-on-bone osteoarthritis confirmed on intraoperative inspection"}}
    ]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a Mako robotic-assisted partial knee replacement based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (6-10 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, approach, registration quality, CT plan review, ligament assessment, robotic bone preparation, trialing results, final implantation, cement technique, outcome
- Be specific about components (sizes, bearing type, insert thickness)
- Explicitly state ligament assessment results (ACL intact, MCL preserved, opposite compartment acceptable)
- Include registration data (checkpoint verified, RMS error)
- Include robotic-specific details (haptic boundary compliance)
- Confirm alignment preservation (native alignment maintained)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**UKA-SPECIFIC SAFETY CONFIRMATION:**
The summary MUST confirm:
1. ACL integrity verified intraoperatively
2. MCL preserved throughout (medial UKA)
3. Opposite compartment cartilage acceptable
4. Haptic boundary compliance maintained
5. No tibial plateau fracture
6. Native alignment preserved

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were assessed and found normal/acceptable.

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
        "procedure_type": {"type": "STRING", "description": "Mako robotic-assisted unicompartmental knee arthroplasty (medial or lateral)"},
        "joint_and_region": {"type": "STRING", "description": "Joint, side, and compartment (e.g., right knee, medial compartment)"},
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "compartment": {"type": "STRING", "description": "Compartment focus: medial, lateral, or N/A"},
                },
                "required": ["phase_name", "start_time", "end_time"],
            },
        },
        "findings": {
            "type": "ARRAY",
            "description": "All pathology and anatomy findings with detailed classification",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Finding ID (F1, F2, etc.)"},
                    "structure": {"type": "STRING", "description": "Anatomical structure (medial_femoral_condyle, medial_tibial_plateau, ACL, MCL, meniscus, cartilage, etc.)"},
                    "description": {"type": "STRING", "description": "Detailed finding description"},
                    "location": {"type": "STRING", "description": "Specific anatomical location"},
                    "classification": {
                        "type": "OBJECT",
                        "description": "Pathology classification details",
                        "properties": {
                            "type": {"type": "STRING", "description": "e.g., bone_on_bone, outerbridge_IV, degenerative, intact"},
                            "grade": {"type": "STRING", "description": "Severity grade (e.g., Outerbridge I-IV)"},
                            "chronicity": {"type": "STRING", "description": "acute, chronic, degenerative"},
                        },
                    },
                    "size": {"type": "STRING", "description": "Size description if applicable"},
                    "compartment": {"type": "STRING", "description": "Compartment: medial, lateral, patellofemoral"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },
        "negative_findings": {
            "type": "ARRAY",
            "description": "Structures assessed and found normal/acceptable — REQUIRED for complete documentation",
            "items": {"type": "STRING"},
        },
        "techniques_performed": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Step ID (I1, I2, etc.)"},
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
        "registration_data": {
            "type": "OBJECT",
            "description": "Mako registration quality metrics",
            "properties": {
                "femoral_painting_complete": {"type": "BOOLEAN"},
                "tibial_painting_complete": {"type": "BOOLEAN"},
                "checkpoint_verified": {"type": "BOOLEAN"},
                "rms_error": {"type": "STRING"},
                "re_registration_needed": {"type": "BOOLEAN"},
            },
        },
        "component_data": {
            "type": "OBJECT",
            "description": "Implant component details",
            "properties": {
                "femoral_component_size": {"type": "STRING"},
                "tibial_baseplate_size": {"type": "STRING"},
                "insert_type": {"type": "STRING", "description": "fixed_bearing or mobile_bearing"},
                "insert_thickness": {"type": "STRING"},
                "cemented": {"type": "BOOLEAN"},
            },
        },
        "gap_assessment": {
            "type": "OBJECT",
            "description": "Flexion/extension gap and stability data",
            "properties": {
                "flexion_gap": {"type": "STRING"},
                "extension_gap": {"type": "STRING"},
                "medial_lateral_balance": {"type": "STRING"},
                "rom_flexion": {"type": "STRING"},
                "rom_extension": {"type": "STRING"},
                "stability": {"type": "STRING"},
            },
        },
        "ligament_assessment": {
            "type": "OBJECT",
            "description": "Intraoperative ligament and compartment assessment",
            "properties": {
                "acl_intact": {"type": "BOOLEAN", "description": "ACL must be intact for UKA"},
                "acl_assessment_details": {"type": "STRING"},
                "mcl_preserved": {"type": "BOOLEAN", "description": "MCL must be preserved during medial UKA"},
                "mcl_assessment_details": {"type": "STRING"},
                "pcl_status": {"type": "STRING"},
                "opposite_compartment_status": {"type": "STRING"},
                "patellofemoral_status": {"type": "STRING"},
            },
        },
        "safety_verification": {
            "type": "OBJECT",
            "description": "UKA-specific safety checklist",
            "properties": {
                "acl_integrity_confirmed": {"type": "BOOLEAN"},
                "acl_integrity_justification": {"type": "STRING"},
                "mcl_preserved": {"type": "BOOLEAN"},
                "mcl_preserved_justification": {"type": "STRING"},
                "haptic_compliance": {"type": "BOOLEAN"},
                "haptic_compliance_justification": {"type": "STRING"},
                "no_tibial_fracture": {"type": "BOOLEAN"},
                "no_component_overhang": {"type": "BOOLEAN"},
                "bearing_stable": {"type": "BOOLEAN"},
                "alignment_preserved": {"type": "BOOLEAN"},
                "alignment_notes": {"type": "STRING"},
                "overcorrection_avoided": {"type": "BOOLEAN"},
            },
        },
        "phase_completeness": {
            "type": "OBJECT",
            "description": "Which major procedure phases were completed",
            "properties": {
                "positioning_draping": {"type": "BOOLEAN"},
                "exposure": {"type": "BOOLEAN"},
                "array_placement": {"type": "BOOLEAN"},
                "registration": {"type": "BOOLEAN"},
                "ct_plan_review": {"type": "BOOLEAN"},
                "ligament_assessment": {"type": "BOOLEAN"},
                "femoral_preparation": {"type": "BOOLEAN"},
                "tibial_preparation": {"type": "BOOLEAN"},
                "trialing": {"type": "BOOLEAN"},
                "final_implantation": {"type": "BOOLEAN"},
                "cementation": {"type": "BOOLEAN"},
                "closure": {"type": "BOOLEAN"},
            },
        },
        "positioning": {
            "type": "OBJECT",
            "description": "Patient positioning and setup",
            "properties": {
                "patient_position": {"type": "STRING"},
                "extremity_setup": {"type": "STRING"},
                "tourniquet": {"type": "STRING"},
                "approach": {"type": "STRING"},
            },
        },
        "perioperative": {
            "type": "OBJECT",
            "description": "Perioperative data estimates",
            "properties": {
                "tourniquet_time": {"type": "STRING"},
                "ebl_estimate": {"type": "STRING"},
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
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure including negative findings and safety confirmation"},
        "operative_attestation": {"type": "STRING", "description": "Placeholder for surgeon-customizable attestation language"},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},
        "estimated_blood_loss": {"type": "STRING"},
        "tourniquet_time": {"type": "STRING"},
    },
    "required": [
        "procedure_type",
        "joint_and_region",
        "findings",
        "negative_findings",
        "safety_verification",
        "billing_codes",
        "procedure_summary",
    ],
}
