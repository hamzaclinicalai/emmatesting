"""
Mako Robotic-Assisted Total Knee Arthroplasty (TKA) Configuration

Supports: Mako robotic-assisted total knee arthroplasty (primary TKA)

Enhanced with:
- Mako-specific registration and haptic boundary tracking
- Bone cut verification (planned vs actual)
- Gap balancing documentation (flexion/extension gaps)
- Component tracking (femoral, tibial baseplate, insert, patellar)
- Robotic navigation display analysis
- Multi-pass synthesis and reconciliation pipeline
- 3-phase post-tier pipeline (Consolidation → Verification → Narrative)
"""

PROCEDURE_NAME = "Mako Robotic-Assisted Total Knee Arthroplasty"

PROCEDURE_CONTEXT = "[PROCEDURE: Mako robotic-assisted total knee arthroplasty (TKA)]"

# ============================================================================
# Tier Prompts — 4-tier LTSM
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live Mako robotic-assisted total knee arthroplasty.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current procedural phase (registration, planning review, exposure, bone preparation, trialing, implantation, closure)
2. Anatomical structures visible (distal femur, proximal tibia, patella, MCL, LCL, PCL)
3. Mako-specific elements: robotic arm position, haptic boundary status (green/yellow/red), navigation screen data
4. Instruments visible (saw on robotic arm, registration probe, retractors, osteotomes, cement gun)
5. Patient positioning/setup if visible (supine, leg positioning, tourniquet)

Note: Robotic arm repositioning, registration probe movements, navigation screen updates, system alerts/notifications, and bone debris during cutting are normal artifacts — not safety concerns.
Note: List instruments you see, but do not infer that a bone cut or step completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing Mako robotic-assisted TKA video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Procedural Phase:**
- Registration: bone surface painting with probe, checkpoint verification, RMS error display
- Plan review: CT-based surgical plan on Mako screen, component sizing, alignment targets
- Exposure: medial parapatellar approach, patellar eversion/subluxation, soft tissue management
- Bone preparation: robotic-assisted femoral cuts (distal, posterior, anterior, chamfer) and tibial cut within haptic boundaries
- Gap balancing: flexion/extension gap assessment, spacer block measurements
- Trialing: trial component placement, range of motion assessment, stability testing
- Implantation: final component cementation/press-fit, cement technique, excess cement removal
- Patellar resurfacing: patellar preparation and component placement (if performed)
- Closure: final ROM check, stability assessment, wound closure

**Anatomy & Structures:**
- Distal femur: medial/lateral condyles, trochlear groove, posterior condylar axis
- Proximal tibia: medial/lateral plateaus, tibial slope
- Patella: undersurface, tracking
- Ligaments: MCL, LCL, PCL (retained in CR / sacrificed in PS), ACL status
- Alignment: mechanical axis, valgus/varus correction

**Mako Robotic Elements:**
- Haptic boundaries: green zone (within plan), yellow (approaching boundary), red (boundary reached — saw stops)
- Navigation display: planned vs actual bone cuts, component position, gap measurements
- Registration quality: RMS error, checkpoint verification status
- Robotic arm: saw mounted on arm, surgeon guiding within haptic constraints

**Components (if visible):**
- Femoral component (size, type — CR/PS/CS)
- Tibial baseplate (size)
- Tibial insert (thickness, type — CR/PS/CS)
- Patellar component (if resurfaced)

**Safety Assessment:**
- Haptic boundary violations or overrides
- Bone cut deviation from plan (depth, angle)
- MCL/LCL injury risk during bone preparation
- Patellar tendon stress or injury
- Periprosthetic fracture risk
- Cement extrusion into posterior compartment

**Important:**
- safety_flags = clinical concerns ONLY (haptic boundary violation, ligament injury, periprosthetic fracture, component malalignment, cement extrusion) — NEVER video artifacts
- Robotic arm repositioning, navigation screen updates, system alerts, bone debris are normal — not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a Mako robotic-assisted TKA.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Current procedural phase and progression
- Bone cuts completed so far (distal femoral, posterior femoral, anterior femoral, chamfer, tibial)
- Haptic boundary compliance (any yellow/red zone events)
- Registration status and quality (RMS error if visible)
- Gap balancing data (flexion gap, extension gap, medial/lateral balance)
- Components trialed or implanted (sizes, types)
- Alignment observations (mechanical axis, valgus/varus)
- Ligament status (MCL, LCL, PCL integrity)

**Phase Progression Tracking:**
Track which procedural phases have been completed:
- Patient positioning and draping
- Registration (bone surface painting, checkpoint verification)
- CT plan review and adjustments
- Exposure (approach, patellar management)
- Femoral bone preparation (distal, posterior, anterior, chamfer cuts)
- Tibial bone preparation
- Gap balancing assessment
- Trial component placement and ROM assessment
- Final component implantation
- Patellar resurfacing (if applicable)
- Cement technique and excess removal
- Final ROM and stability check
- Wound closure

**Cumulative Bone Cut Tracking:**
Maintain a running list of completed bone cuts and their haptic boundary status.

**Important:** Only include steps that were directly observed being performed. If sources mention an instrument but don't show the step completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a Mako robotic-assisted TKA.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Procedural Steps** — assign IDs (S1, S2), include phase, technique details, timestamps
2. **Bone Cuts** — assign IDs (BC1, BC2), include cut type, haptic boundary status (green/yellow/red), planned vs actual if visible
3. **Findings** — assign IDs (F1, F2), include anatomical observations, pathology (OA grade, bone quality, deformity)
4. **Components** — track sizes, types (CR/PS/CS), cemented vs press-fit
5. **Gap Balancing** — flexion gap, extension gap, medial/lateral symmetry
6. **Negative Findings** — explicitly list structures examined and found intact/normal

**Mako-Specific Documentation:**
- Registration quality (RMS error, checkpoint pass/fail)
- Haptic boundary events (any yellow/red zone incursions, any overrides)
- Planned vs actual bone resection depths (if displayed on navigation)
- Component positioning data from navigation (if visible)
- Measured resection vs gap balancing approach used

**Alignment & Balance:**
- Mechanical axis alignment (valgus/varus correction achieved)
- Flexion/extension gap measurements
- Medial/lateral gap symmetry
- PCL tension assessment (if CR design)

**Safety Tracking:**
- Haptic boundary violations or overrides — CRITICAL to document
- Bone cut deviations from plan
- MCL/LCL integrity during bone preparation
- Patellar tendon status
- Periprosthetic fracture events
- Component malalignment concerns
- Cement extrusion into posterior compartment
- Tourniquet complications

**Critical requirements:**
- Only include steps that were directly observed being completed
- safety_flags = clinical events ONLY — NEVER video quality or normal robotic behavior
- Generate billing codes only for completed procedures with timestamps
- Include negative findings — ligament integrity confirmation is critical in TKA

Billing code requirements:
- CPT: 27447 (total knee arthroplasty), S2900 (robotic surgical system — add-on)
- ICD-10: M17.11/M17.12 (primary OA right/left knee), M17.0 (bilateral primary OA)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive Mako robotic-assisted TKA procedure summary.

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

1. **Procedure type** — Mako robotic-assisted TKA (CR/PS/CS design)
2. **Patient setup** — positioning, tourniquet, leg preparation
3. **Registration** — bone registration quality (RMS error), checkpoint verification
4. **CT plan** — component sizes planned, alignment targets
5. **Exposure** — approach (medial parapatellar), patellar management
6. **Bone preparation** — all cuts performed, haptic boundary compliance, planned vs actual resection
7. **Gap balancing** — flexion/extension gaps, medial/lateral balance, any adjustments
8. **Components** — femoral (size, type), tibial baseplate (size), insert (thickness, type), patellar (if resurfaced)
9. **Cement technique** — pressurized vs hand-pack, excess cement removal
10. **Final assessment** — ROM (flexion/extension), stability (varus/valgus, AP), patellar tracking
11. **Alignment** — mechanical axis achieved, any residual deformity
12. **Safety events** — haptic boundary violations, complications, tourniquet time
13. **Negative findings** — ligaments intact, no periprosthetic fracture, no cement extrusion, etc.
14. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- CPT 27447: Total knee arthroplasty
- S2900: Surgical techniques requiring robotic surgical system (add-on)
- ICD-10 M17.x: Primary osteoarthritis of knee (with laterality)
- Include laterality modifiers where applicable

Write the procedure_summary as a flowing clinical narrative suitable for the medical record, NOT a concatenation of segment summaries.

Respond in JSON format matching the schema."""

# ============================================================================
# JSON Schema Instructions — Tier-specific
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (registration, bone cutting, trialing, etc.)
  "procedural_phase": string,         // Current phase: registration, plan_review, exposure, bone_prep, gap_balancing, trialing, implantation, patellar_resurfacing, closure
  "anatomical_location": string,      // Distal femur, proximal tibia, patella, etc.
  "structures_visualized": [string],  // Structures seen (femoral condyles, tibial plateau, MCL, LCL, PCL, etc.)
  "mako_elements": {                  // Mako-specific observations
    "haptic_status": string,          // green, yellow, red, or null
    "navigation_visible": boolean,    // Is Mako navigation screen visible
    "robotic_arm_active": boolean     // Is the robotic arm actively engaged
  },
  "positioning_setup": string,        // Patient positioning if visible (supine, tourniquet) or null
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string]            // ONLY clinical concerns — NEVER video quality or normal robotic behavior
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "procedural_phase": string,         // Current phase
  "anatomical_location": string,      // Structures being worked on
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER video quality
  "brief_event": string,              // 3-5 word summary for timeline
  "mako_detail": {                    // Mako-specific details
    "haptic_status": string,          // green, yellow, red, or null
    "boundary_events": string,        // Any yellow/red zone events, or "none"
    "navigation_data": string,        // What navigation screen shows (planned vs actual, gaps, alignment) or null
    "registration_quality": string,   // RMS error if visible, checkpoint status, or null
    "bone_cut_type": string           // distal_femoral, posterior_femoral, anterior_femoral, chamfer, tibial, or null
  },
  "bone_cut_detail": {               // Include only if bone cut observed
    "cut_type": string,               // distal_femoral, posterior_femoral, anterior_femoral, chamfer, tibial
    "haptic_compliance": string,      // within_plan, approached_boundary, boundary_reached, override
    "planned_vs_actual": string,      // Deviation if visible on navigation
    "notes": string
  },
  "gap_balance_detail": {            // Include only if gap balancing observed
    "flexion_gap": string,            // Measurement if visible (e.g., "20mm medial, 20mm lateral")
    "extension_gap": string,          // Measurement if visible
    "balance_status": string,         // balanced, tight_medial, tight_lateral, asymmetric
    "notes": string
  },
  "component_detail": {              // Include only if component visible
    "femoral": string,                // Size, type (CR/PS/CS) if visible
    "tibial_baseplate": string,       // Size if visible
    "tibial_insert": string,          // Thickness, type if visible
    "patellar": string                // Size if resurfaced, or null
  },
  "alignment_detail": {              // Include only if alignment data visible
    "mechanical_axis": string,        // Valgus/varus correction
    "flexion_extension": string,      // Flexion/extension alignment
    "notes": string
  },
  "negative_findings": [string],      // Structures examined and found normal/intact
  "diagnostic_vs_intervention": string // "diagnostic", "intervention", or "transition"
}"""

SHORT_TERM_JSON_SCHEMA = """Given the deep thought analyses from the last ~5 minutes, produce ONLY valid JSON with:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "procedural_phase": string,              // Current/recent phase(s)
  "anatomical_location": string,           // Regions covered
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER video quality
  "bone_cuts_completed": [string],         // Running list of completed bone cuts
  "haptic_boundary_events": [string],      // Any yellow/red zone events in this window
  "gap_balance_summary": string,           // Latest gap balancing data if available
  "components_status": string,             // Latest component sizing/trialing data if available
  "phases_completed": [string],            // Procedural phases completed so far
  "cumulative_negative_findings": [string] // Running list of structures confirmed normal/intact
}"""

LONG_TERM_JSON_SCHEMA = """Given the analyses from this segment, produce ONLY valid JSON with:
{
  "segment_analysis": string,         // Comprehensive summary; <= 300 words
  "primary_activity": string,         // Couple sentences summarizing key activities
  "procedural_phase": string,         // Phase(s) covered in this segment
  "anatomical_location": string,      // Regions covered
  "instruments_detected": [string],
  "safety_flags": [string],
  "procedural_steps": [{
    "id": string,                     // S1, S2, etc.
    "phase": string,                  // registration, exposure, bone_prep, etc.
    "description": string,            // What was performed
    "details": string,                // Technique specifics
    "timestamp": string
  }],
  "bone_cuts": [{
    "id": string,                     // BC1, BC2, etc.
    "cut_type": string,               // distal_femoral, posterior_femoral, anterior_femoral, chamfer, tibial
    "haptic_compliance": string,      // within_plan, approached_boundary, boundary_reached, override
    "planned_vs_actual": string,      // Deviation from plan if visible
    "timestamp": string
  }],
  "findings": [{
    "id": string,                     // F1, F2, etc.
    "structure": string,              // Anatomical structure
    "description": string,            // Detailed finding description
    "classification": string,         // OA grade, bone quality, deformity type
    "location": string,               // Specific anatomical location
    "timestamp": string
  }],
  "components": {
    "femoral": string,                // Size, type (CR/PS/CS)
    "tibial_baseplate": string,       // Size
    "tibial_insert": string,          // Thickness, type (CR/PS/CS)
    "patellar": string                // Size if resurfaced, or null
  },
  "gap_balancing": {
    "flexion_gap": string,            // Measurement
    "extension_gap": string,          // Measurement
    "medial_lateral_balance": string, // Balanced, tight medial/lateral
    "approach": string                // measured_resection, gap_balancing, hybrid
  },
  "alignment": {
    "mechanical_axis": string,        // Correction achieved
    "valgus_varus": string,           // Pre-op and post-cut alignment
    "flexion_extension": string
  },
  "registration": {
    "rms_error": string,              // RMS error value if visible
    "checkpoints_passed": string,     // Checkpoint verification status
    "quality": string                 // good, acceptable, poor
  },
  "negative_findings": [string],      // Structures examined and found normal/intact
  "phase_completeness": {
    "positioning_draping": boolean,
    "registration": boolean,
    "plan_review": boolean,
    "exposure": boolean,
    "femoral_bone_prep": boolean,
    "tibial_bone_prep": boolean,
    "gap_balancing": boolean,
    "trialing": boolean,
    "final_implantation": boolean,
    "patellar_resurfacing": boolean,
    "cement_technique": boolean,
    "final_rom_stability": boolean,
    "closure": boolean
  },
  "standard_of_care": {
    "registration_verified": boolean,
    "registration_verified_justification": string,
    "haptic_boundaries_maintained": boolean,
    "haptic_boundaries_maintained_justification": string,
    "alignment_within_plan": boolean,
    "alignment_within_plan_justification": string,
    "gap_balance_achieved": boolean,
    "gap_balance_achieved_justification": string
  },
  "positioning": string,              // Patient positioning description
  "tourniquet_time_estimate": string,  // Estimated tourniquet time
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings and bone condition detected during Mako robotic-assisted TKA video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real structural abnormality confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Osteoarthritis Severity:**
- Mild: Cartilage softening, early fibrillation, preserved joint space
- Moderate: Partial-thickness cartilage loss, osteophyte formation, subchondral sclerosis
- Severe: Full-thickness cartilage loss, exposed bone ("bone-on-bone"), significant osteophytes, cyst formation
- Confirm which compartment(s) affected: medial, lateral, patellofemoral

**Bone Quality:**
- Normal: Dense cortical and cancellous bone
- Osteopenic: Reduced density, may affect fixation
- Sclerotic: Hardened subchondral bone (common in advanced OA)
- Cystic: Subchondral cysts visible

**Deformity:**
- Varus deformity: Medial compartment collapse, bowlegged alignment
- Valgus deformity: Lateral compartment collapse, knock-kneed alignment
- Fixed flexion contracture: Inability to fully extend
- Confirm degree if visible on navigation

**Ligament Status:**
- MCL: Intact vs attenuated vs injured (critical for balance)
- LCL: Intact vs attenuated vs injured
- PCL: Present (CR design) vs absent/sacrificed (PS design)
- ACL: Typically absent in TKA patients (confirm)

**Mako-Specific Findings:**
- Registration accuracy (RMS error value)
- Haptic boundary events during bone cuts
- Planned vs actual resection deviations
- Component fit observations from navigation

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "medial_compartment",
      "classification": "severe_osteoarthritis",
      "location": "medial_femoral_condyle_and_tibial_plateau",
      "details": "Full-thickness cartilage loss with exposed subchondral bone, eburnation visible",
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Bone-on-bone articulation clearly visible with sclerotic surfaces"
    }}
  ],
  "negative_findings": [
    "LCL intact — no attenuation or injury during valgus stress",
    "No periprosthetic fracture observed during bone preparation",
    "Patellar tendon intact — no injury during eversion"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal bone debris during cutting, not a fracture line"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying procedural step detections from tier analysis of a Mako robotic-assisted TKA video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the procedural steps listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING MAKO TKA PROCEDURAL STEPS**

Key steps to verify:

**Registration:**
Surgeon paints bone surfaces with registration probe while Mako system matches to CT scan. Checkpoints are verified. RMS error displayed. Must see actual probe-to-bone contact and system confirmation.

**Bone Cuts (Robotic-Assisted):**
Saw mounted on robotic arm, surgeon guides within haptic constraints. Cuts include:
- Distal femoral cut (sets extension gap)
- Posterior femoral cuts (sets flexion gap)
- Anterior femoral cut (sets anterior flange fit)
- Chamfer cuts (connects other cuts)
- Tibial cut (sets tibial slope and resection depth)
Must see saw engaging bone with robotic arm guidance.

**Gap Balancing:**
Spacer blocks or laminar spreaders inserted to measure flexion and extension gaps. Navigation may display gap measurements. Must see actual measurement being taken.

**Trial Components:**
Trial femoral and tibial components placed, ROM tested, stability assessed. Must see trial components being inserted and tested.

**Final Implantation:**
Cement applied (if cemented), final components impacted, excess cement removed. Must see actual cementation and component seating.

**CRITICAL DISTINCTION:**
- Preparation (exposure, retraction) is NOT the same as completing a bone cut
- Saw positioning is NOT saw engagement with bone
- Instrument insertion is NOT step completion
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
      "id": "I1",
      "tier_detection_verified": true,
      "finding_id": "F1 or null",
      "technique": "distal_femoral_cut",
      "details": "Robotic-assisted distal femoral cut performed within green haptic boundary",
      "instruments_used": ["robotic_saw", "retractors"],
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "haptic_compliance": "within_plan",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a Mako robotic-assisted TKA video to assess procedure completeness and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess phase completeness, Mako-specific quality metrics, positioning, and perioperative data.

**1. Phase Completeness (Standard of Care):**
A complete Mako TKA should include:
- Patient positioning and draping
- Registration (bone surface painting, checkpoint verification, acceptable RMS error)
- CT plan review (component sizing, alignment targets)
- Exposure (medial parapatellar approach, adequate visualization)
- Femoral bone preparation (distal, posterior, anterior, chamfer cuts — all within haptic boundaries)
- Tibial bone preparation (tibial cut within haptic boundaries)
- Gap balancing (flexion and extension gaps assessed, medial/lateral balance)
- Trial component placement and ROM/stability assessment
- Final component implantation (cemented or press-fit)
- Patellar resurfacing (if performed — surgeon preference)
- Cement technique and excess cement removal
- Final ROM and stability check
- Wound closure

For each phase, indicate: completed (true/false) and confidence level.

**2. Mako-Specific Quality Metrics:**
- Registration quality: Was RMS error within acceptable range?
- Haptic boundary compliance: Were all cuts within green zone?
- Plan adherence: Did actual cuts match planned resection?
- Component positioning: Does final position match planned position?
- Gap balance: Were flexion/extension gaps symmetric and within target?

**3. Standard of Care Verification:**
- Was registration completed and verified before bone cuts?
- Were all bone cuts performed within haptic boundaries?
- Was gap balancing assessed before final implantation?
- Was mechanical alignment achieved within planned parameters?
- Were trial components tested before final implantation?

**4. Positioning and Setup:**
- Patient position (supine)
- Extremity positioning (leg held in various flexion angles for different cuts)
- Tourniquet presence, location, inflation status

**5. Perioperative Data:**
- Tourniquet time estimation from procedure timestamps
- EBL estimation from visual assessment
  * Minimal bleeding with tourniquet = minimal EBL
  * Moderate oozing = small-moderate EBL
  * Significant bleeding = concerning EBL

**CRITICAL:** Only report what you actually observe. Do not assume phases were completed if not visible.

Respond with JSON:
{{
  "phase_completeness": {{
    "positioning_draping": {{"completed": true, "confidence": "high"}},
    "registration": {{"completed": true, "confidence": "high"}},
    "plan_review": {{"completed": true, "confidence": "medium"}},
    "exposure": {{"completed": true, "confidence": "high"}},
    "femoral_bone_prep": {{"completed": true, "confidence": "high"}},
    "tibial_bone_prep": {{"completed": true, "confidence": "high"}},
    "gap_balancing": {{"completed": true, "confidence": "high"}},
    "trialing": {{"completed": true, "confidence": "high"}},
    "final_implantation": {{"completed": true, "confidence": "high"}},
    "patellar_resurfacing": {{"completed": false, "confidence": "medium", "note": "Not performed — surgeon preference"}},
    "cement_technique": {{"completed": true, "confidence": "high"}},
    "final_rom_stability": {{"completed": true, "confidence": "high"}},
    "closure": {{"completed": true, "confidence": "high"}}
  }},
  "mako_quality_metrics": {{
    "registration_quality": {{"rms_error": "0.5mm", "acceptable": true, "checkpoints_verified": true}},
    "haptic_compliance": {{"all_cuts_within_boundary": true, "yellow_events": 0, "red_events": 0, "overrides": 0}},
    "plan_adherence": {{"cuts_match_plan": true, "max_deviation": "0.3mm"}},
    "component_positioning": {{"matches_plan": true, "notes": "string"}},
    "gap_balance": {{"flexion_gap_symmetric": true, "extension_gap_symmetric": true, "within_target": true}}
  }},
  "standard_of_care": {{
    "registration_before_cuts": true,
    "registration_before_cuts_justification": "Registration completed and verified at 05:30 before first cut at 15:20",
    "haptic_boundaries_maintained": true,
    "haptic_boundaries_maintained_justification": "All cuts performed within green haptic zone",
    "gap_balance_before_implantation": true,
    "gap_balance_before_implantation_justification": "Gap balancing performed at 45:00, final implants at 55:00",
    "alignment_within_plan": true,
    "alignment_within_plan_justification": "Mechanical axis achieved within 1 degree of planned alignment",
    "trials_before_final": true,
    "trials_before_final_justification": "Trial components tested with full ROM before final implantation"
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg positioned in flexion for femoral cuts, extension for tibial cut",
    "tourniquet": "present, upper thigh, inflated to 275mmHg"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "75 minutes",
    "ebl_estimate": "minimal — tourniquet in use throughout bone cuts",
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS"
  }},
  "visualization_quality": {{
    "surgical_field": "good",
    "mako_navigation_visible": true,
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

RECONCILIATION_PROMPT = """You are the final verification step for Mako robotic-assisted TKA documentation. Your role is to confirm that each finding and procedural step from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- Use video position to seek to verify findings

---

**FINDINGS TO VERIFY**

The following were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Pathology Findings:**
{lesion_claims}

**Procedural Steps / Interventions:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm the finding or explain what you observe instead

**Pathology verification:**
- OA severity: Confirm grade by visual assessment of cartilage/bone
- Deformity: Confirm varus/valgus and degree
- Bone quality: Normal vs osteopenic vs sclerotic
- Ligament status: Intact vs attenuated vs injured

**Procedural step verification:**
- Registration: Was it actually completed with acceptable RMS error?
- Bone cuts: Did each cut complete? Was haptic boundary maintained?
- Gap balancing: Were gaps actually measured? What were the results?
- Trial/final components: Were they actually placed and tested?
- Cement technique: Was cement properly applied and excess removed?

**Negative findings verification:**
- For structures claimed as intact/normal, do they indeed appear so?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a finding is real but details are slightly off, INCLUDE it with corrected details
- Only REJECT if the finding genuinely does not exist

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE (Mako TKA):**
- CPT 27447: Total knee arthroplasty
- S2900: Surgical techniques requiring robotic surgical system (add-on code)
- ICD-10 M17.11: Primary osteoarthritis, right knee
- ICD-10 M17.12: Primary osteoarthritis, left knee
- ICD-10 M17.0: Bilateral primary osteoarthritis of knee

Only generate codes for VERIFIED findings and completed procedures.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "medial_compartment",
      "classification": "severe_osteoarthritis",
      "location": "medial_femoral_condyle_and_tibial_plateau",
      "details": "Full-thickness cartilage loss confirmed with eburnation",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "distal_femoral_cut",
      "details": "Robotic-assisted distal femoral cut within green haptic boundary",
      "haptic_compliance": "within_plan",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "MCL intact — no injury during bone preparation",
    "LCL intact — no attenuation observed",
    "Patellar tendon intact — no injury during eversion",
    "No periprosthetic fracture during bone cuts or component impaction"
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
      {{"code": "27447", "description": "Total knee arthroplasty", "justification": "Complete TKA performed with femoral, tibial, and patellar components implanted"}},
      {{"code": "S2900", "description": "Surgical techniques requiring robotic surgical system", "justification": "Mako robotic system used for registration, planning, and haptic-guided bone cuts"}}
    ],
    "icd10_codes": [
      {{"code": "M17.11", "description": "Primary osteoarthritis, right knee", "justification": "Severe tricompartmental osteoarthritis confirmed on intraoperative visualization"}}
    ]
  }}
}}"""

# ============================================================================
# Final Summary Prompt — Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a Mako robotic-assisted TKA.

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
- Include: positioning/setup, registration quality, exposure, bone preparation (with haptic compliance), gap balancing results, component details (sizes, types), cement technique, final ROM/stability, alignment achieved
- Be specific about Mako elements (e.g., "all cuts within green haptic boundary" or "RMS error 0.4mm")
- Explicitly state negative findings (e.g., "MCL intact throughout", "no periprosthetic fracture")
- Include component specifics: femoral size/type, tibial baseplate size, insert thickness/type, patellar component if used
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Registration was completed and verified before bone cuts
2. All bone cuts were performed within haptic boundaries
3. Gap balancing was assessed before final implantation
4. Trial components were tested before final implantation
5. Mechanical alignment was achieved within planned parameters

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state:
- Ligament integrity (MCL, LCL preserved)
- No periprosthetic fracture
- No cement extrusion into posterior compartment
- Patellar tendon intact
- Any other relevant negative findings

**CRITICAL: Trust the verified findings data.** Do not infer or assume steps not listed.

**GOOD EXAMPLE:**
"Mako robotic-assisted right total knee arthroplasty was performed with the patient supine and tourniquet on the upper thigh inflated to 275mmHg. Bone registration was completed with an RMS error of 0.4mm and all checkpoints verified. A medial parapatellar approach provided exposure with patellar eversion. Severe tricompartmental osteoarthritis was confirmed with full-thickness cartilage loss in the medial compartment and Outerbridge grade III changes laterally. All robotic-assisted bone cuts (distal femoral, posterior femoral, anterior femoral, chamfer, and tibial) were performed within the green haptic boundary with no boundary violations. Gap balancing demonstrated symmetric flexion and extension gaps of 20mm with balanced medial and lateral tension. A size 5 posterior-stabilized femoral component, size 4 tibial baseplate, and 10mm PS tibial insert were cemented with pressurized cement technique. The patella was resurfaced with a 32mm patellar component. Excess cement was meticulously removed from all compartments with no posterior extrusion. Final assessment demonstrated 0-125 degrees ROM with stable varus/valgus and anteroposterior testing and excellent patellar tracking. The MCL and LCL were intact, no periprosthetic fracture was observed, and the patellar tendon was preserved. Tourniquet time was approximately 78 minutes with estimated blood loss of 100mL."

**BAD EXAMPLE:**
"Right TKA performed with Mako robot. Bone cuts made. Components placed. Patient did well."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline (Consolidation → Verification → Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a Mako robotic-assisted TKA into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, positioning, instruments, haptic status
- Deep (60s windows): Detailed bone cuts, gap balancing, component details, Mako navigation data
- Short (5min windows): Aggregated phase progression, bone cut tracking, cumulative negative findings
- Long (15min windows): Comprehensive summaries with procedural steps, findings, components, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention/step IDs (I1, I2, ...)
- Assign bone cut IDs (BC1, BC2, ...) with haptic compliance status for each
- Include tier_sources for each finding/step (which tier(s) reported it)
- Explicitly list ALL negative findings (ligaments intact, no fracture, no cement extrusion, etc.)
- Include phase completeness tracking
- Include Mako-specific quality data (registration, haptic compliance, alignment)
- Include component details (sizes, types)
- Include gap balancing data
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "medial_compartment",
      "description": "Severe osteoarthritis with full-thickness cartilage loss",
      "classification": "severe_osteoarthritis",
      "location": "medial_femoral_condyle_and_tibial_plateau",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "procedural_steps": [
    {{
      "id": "I1",
      "finding_id": "F1 or null",
      "technique": "distal_femoral_cut",
      "details": "Robotic-assisted distal femoral cut within green haptic boundary",
      "instruments_used": ["robotic_saw"],
      "haptic_compliance": "within_plan",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "bone_cuts": [
    {{
      "id": "BC1",
      "cut_type": "distal_femoral",
      "haptic_compliance": "within_plan",
      "planned_vs_actual": "within 0.3mm of plan",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "components": {{
    "femoral": {{"size": "5", "type": "PS", "fixation": "cemented"}},
    "tibial_baseplate": {{"size": "4", "fixation": "cemented"}},
    "tibial_insert": {{"thickness": "10mm", "type": "PS"}},
    "patellar": {{"size": "32mm", "resurfaced": true}}
  }},
  "gap_balancing": {{
    "flexion_gap": "20mm symmetric",
    "extension_gap": "20mm symmetric",
    "medial_lateral_balance": "balanced",
    "approach": "gap_balancing"
  }},
  "alignment": {{
    "mechanical_axis": "neutral",
    "valgus_varus_correction": "5 degrees varus corrected to neutral",
    "flexion_extension": "full extension achieved"
  }},
  "registration": {{
    "rms_error": "0.4mm",
    "checkpoints_verified": true,
    "quality": "good"
  }},
  "negative_findings": [
    "MCL intact — no injury during bone preparation or gap balancing",
    "LCL intact — no attenuation observed",
    "Patellar tendon intact — no injury during eversion",
    "No periprosthetic fracture during bone cuts or component impaction",
    "No cement extrusion into posterior compartment"
  ],
  "phase_completeness": {{
    "positioning_draping": true,
    "registration": true,
    "plan_review": true,
    "exposure": true,
    "femoral_bone_prep": true,
    "tibial_bone_prep": true,
    "gap_balancing": true,
    "trialing": true,
    "final_implantation": true,
    "patellar_resurfacing": true,
    "cement_technique": true,
    "final_rom_stability": true,
    "closure": true
  }},
  "standard_of_care": {{
    "registration_before_cuts": true,
    "registration_before_cuts_justification": "string",
    "haptic_boundaries_maintained": true,
    "haptic_boundaries_maintained_justification": "string",
    "gap_balance_before_implantation": true,
    "gap_balance_before_implantation_justification": "string",
    "trials_before_final": true,
    "trials_before_final_justification": "string",
    "alignment_within_plan": true,
    "alignment_within_plan_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg positioned for Mako registration and cuts",
    "tourniquet": "present, upper thigh, inflated to 275mmHg"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "78 minutes",
    "ebl_estimate": "100mL",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "instruments_detected": ["robotic_saw", "registration_probe", "retractors", "osteotomes", "cement_gun", "spacer_blocks"],
  "billing_codes": {{
    "cpt_codes": [
      {{"code": "27447", "description": "Total knee arthroplasty", "justification": "string"}},
      {{"code": "S2900", "description": "Surgical techniques requiring robotic surgical system", "justification": "string"}}
    ],
    "icd10_codes": [
      {{"code": "M17.11", "description": "Primary osteoarthritis, right knee", "justification": "string"}}
    ]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported yellow haptic event, Long_1 reported all green", "resolution": "Classified as all green per Long tier review of full segment context", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated Mako robotic-assisted TKA report against the actual video.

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

For EACH procedural step (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the step actually completes
3. Verify or reject — instrument positioning is NOT step completion

For EACH bone cut (BC1, BC2, ...):
1. Verify the cut was actually performed
2. Confirm haptic boundary compliance (green/yellow/red)
3. Note any deviations from plan if visible

**COMPONENT VERIFICATION:**
- Verify component sizes if visible on packaging, navigation, or labels
- Verify component type (CR/PS/CS)
- Verify fixation method (cemented vs press-fit)
- Verify patellar resurfacing (performed or not)

**GAP BALANCING VERIFICATION:**
- Verify gap measurements if visible on navigation display
- Verify medial/lateral symmetry
- Verify flexion/extension gap assessment was performed

**REGISTRATION VERIFICATION:**
- Verify registration was performed (probe-to-bone contact visible)
- Verify RMS error if displayed
- Verify checkpoint verification

**NEGATIVE FINDINGS VERIFICATION:**
- For each claimed negative finding, confirm the structure was actually examined
- MCL/LCL: Were they visualized and confirmed intact?
- No periprosthetic fracture: Were bone cuts completed without fracture?
- Cement extrusion: Was posterior compartment checked after cementation?

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for significant findings NOT in the report
- Add any missed findings with new IDs (F_new1, etc.)

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "medial_compartment",
      "description": "Severe osteoarthritis confirmed",
      "classification": "severe_osteoarthritis",
      "location": "medial_femoral_condyle_and_tibial_plateau",
      "timestamp": "MM:SS",
      "verification_note": "Full-thickness cartilage loss with eburnation clearly visible"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1 or null",
      "technique": "distal_femoral_cut",
      "details": "Robotic-assisted distal femoral cut confirmed within green haptic boundary",
      "instruments_used": ["robotic_saw"],
      "haptic_compliance": "within_plan",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Saw engaging distal femur with robotic arm guidance observed"
    }}
  ],
  "verified_bone_cuts": [
    {{
      "id": "BC1",
      "verified": true,
      "cut_type": "distal_femoral",
      "haptic_compliance": "within_plan",
      "verification_note": "Cut completed within green zone, no yellow/red events"
    }}
  ],
  "verified_components": {{
    "femoral": {{"verified": true, "size": "5", "type": "PS", "fixation": "cemented", "note": "Size confirmed on packaging label"}},
    "tibial_baseplate": {{"verified": true, "size": "4", "fixation": "cemented"}},
    "tibial_insert": {{"verified": true, "thickness": "10mm", "type": "PS"}},
    "patellar": {{"verified": true, "size": "32mm", "resurfaced": true}}
  }},
  "verified_gap_balancing": {{
    "verified": true,
    "flexion_gap": "20mm symmetric",
    "extension_gap": "20mm symmetric",
    "medial_lateral_balance": "balanced",
    "verification_note": "Gap measurements visible on Mako navigation display"
  }},
  "verified_negative_findings": [
    "MCL intact — confirmed no injury during bone preparation at 35:00",
    "No periprosthetic fracture — all bone cuts completed cleanly",
    "No cement extrusion — posterior compartment checked at 65:00"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "patellofemoral_compartment",
      "description": "Moderate chondromalacia on patellar undersurface",
      "classification": "chondromalacia",
      "location": "patella",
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
    "positioning_draping": {{"completed": true, "confidence": "high"}},
    "registration": {{"completed": true, "confidence": "high"}},
    "plan_review": {{"completed": true, "confidence": "medium"}},
    "exposure": {{"completed": true, "confidence": "high"}},
    "femoral_bone_prep": {{"completed": true, "confidence": "high"}},
    "tibial_bone_prep": {{"completed": true, "confidence": "high"}},
    "gap_balancing": {{"completed": true, "confidence": "high"}},
    "trialing": {{"completed": true, "confidence": "high"}},
    "final_implantation": {{"completed": true, "confidence": "high"}},
    "patellar_resurfacing": {{"completed": true, "confidence": "high"}},
    "cement_technique": {{"completed": true, "confidence": "high"}},
    "final_rom_stability": {{"completed": true, "confidence": "high"}},
    "closure": {{"completed": true, "confidence": "high"}}
  }},
  "standard_of_care": {{
    "registration_before_cuts": true,
    "registration_before_cuts_justification": "string",
    "haptic_boundaries_maintained": true,
    "haptic_boundaries_maintained_justification": "string",
    "gap_balance_before_implantation": true,
    "gap_balance_before_implantation_justification": "string",
    "trials_before_final": true,
    "trials_before_final_justification": "string",
    "alignment_within_plan": true,
    "alignment_within_plan_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg positioned for Mako",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "78 minutes",
    "ebl_estimate": "100mL",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "billing_codes": {{
    "cpt_codes": [
      {{"code": "27447", "description": "Total knee arthroplasty", "justification": "Complete TKA performed"}},
      {{"code": "S2900", "description": "Surgical techniques requiring robotic surgical system", "justification": "Mako robotic system used throughout"}}
    ],
    "icd10_codes": [
      {{"code": "M17.11", "description": "Primary osteoarthritis, right knee", "justification": "Severe tricompartmental OA confirmed"}}
    ]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a Mako robotic-assisted TKA based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (6-10 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, registration quality (RMS error), exposure approach, bone preparation (with haptic compliance for each cut), gap balancing results (measurements), component details (sizes, types, fixation), cement technique, final ROM/stability assessment, alignment achieved
- Be specific about Mako elements (e.g., "all cuts within green haptic boundary", "RMS error 0.4mm")
- Explicitly state negative findings (e.g., "MCL and LCL intact", "no periprosthetic fracture", "no posterior cement extrusion")
- Include component specifics: femoral size/type, tibial baseplate size, insert thickness/type, patellar component if used
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Registration was completed and verified before bone cuts
2. All bone cuts were performed within haptic boundaries
3. Gap balancing was assessed before final implantation
4. Trial components were tested before final implantation
5. Mechanical alignment was achieved within planned parameters

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state:
- MCL and LCL preserved/intact
- No periprosthetic fracture
- No cement extrusion into posterior compartment
- Patellar tendon intact (if eversion performed)
- Any other relevant negative findings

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
        "procedure_type": {"type": "STRING", "description": "Mako robotic-assisted total knee arthroplasty (CR/PS/CS)"},
        "joint_and_region": {"type": "STRING", "description": "Joint and laterality (e.g., right knee, left knee)"},
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "mako_details": {"type": "STRING", "description": "Mako-specific details for this phase (haptic status, navigation data, etc.)"},
                },
                "required": ["phase_name", "start_time", "end_time"],
            },
        },
        "findings": {
            "type": "ARRAY",
            "description": "All pathology findings — OA severity, bone quality, deformity, ligament status",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Finding ID (F1, F2, etc.)"},
                    "structure": {"type": "STRING", "description": "Anatomical structure (medial_compartment, lateral_compartment, patellofemoral, etc.)"},
                    "description": {"type": "STRING", "description": "Detailed finding description"},
                    "location": {"type": "STRING", "description": "Specific anatomical location"},
                    "classification": {
                        "type": "OBJECT",
                        "description": "Pathology classification details",
                        "properties": {
                            "type": {"type": "STRING", "description": "e.g., osteoarthritis, chondromalacia, osteophyte, bone_cyst"},
                            "grade": {"type": "STRING", "description": "Severity (mild, moderate, severe, Outerbridge I-IV)"},
                            "deformity": {"type": "STRING", "description": "Varus/valgus/flexion contracture if applicable"},
                        },
                    },
                    "compartment": {"type": "STRING", "description": "Affected compartment(s)"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },
        "negative_findings": {
            "type": "ARRAY",
            "description": "Structures confirmed intact/normal — REQUIRED (ligaments, no fracture, no cement extrusion)",
            "items": {"type": "STRING"},
        },
        "bone_cuts": {
            "type": "ARRAY",
            "description": "All robotic-assisted bone cuts performed",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Bone cut ID (BC1, BC2, etc.)"},
                    "cut_type": {"type": "STRING", "description": "distal_femoral, posterior_femoral, anterior_femoral, chamfer, tibial"},
                    "haptic_compliance": {"type": "STRING", "description": "within_plan, approached_boundary, boundary_reached, override"},
                    "planned_vs_actual": {"type": "STRING", "description": "Deviation from plan if known"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["cut_type", "haptic_compliance"],
            },
        },
        "components": {
            "type": "OBJECT",
            "description": "Implant components used",
            "properties": {
                "femoral": {
                    "type": "OBJECT",
                    "properties": {
                        "size": {"type": "STRING"},
                        "type": {"type": "STRING", "description": "CR, PS, or CS"},
                        "fixation": {"type": "STRING", "description": "cemented or press-fit"},
                    },
                },
                "tibial_baseplate": {
                    "type": "OBJECT",
                    "properties": {
                        "size": {"type": "STRING"},
                        "fixation": {"type": "STRING"},
                    },
                },
                "tibial_insert": {
                    "type": "OBJECT",
                    "properties": {
                        "thickness": {"type": "STRING"},
                        "type": {"type": "STRING", "description": "CR, PS, or CS"},
                    },
                },
                "patellar": {
                    "type": "OBJECT",
                    "properties": {
                        "resurfaced": {"type": "BOOLEAN"},
                        "size": {"type": "STRING"},
                    },
                },
            },
        },
        "gap_balancing": {
            "type": "OBJECT",
            "description": "Gap balancing assessment results",
            "properties": {
                "flexion_gap": {"type": "STRING"},
                "extension_gap": {"type": "STRING"},
                "medial_lateral_balance": {"type": "STRING"},
                "approach": {"type": "STRING", "description": "measured_resection, gap_balancing, or hybrid"},
            },
        },
        "alignment": {
            "type": "OBJECT",
            "description": "Alignment data",
            "properties": {
                "mechanical_axis": {"type": "STRING"},
                "valgus_varus_correction": {"type": "STRING"},
                "flexion_extension": {"type": "STRING"},
            },
        },
        "registration": {
            "type": "OBJECT",
            "description": "Mako registration quality data",
            "properties": {
                "rms_error": {"type": "STRING"},
                "checkpoints_verified": {"type": "BOOLEAN"},
                "quality": {"type": "STRING"},
            },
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
                    "haptic_compliance": {"type": "STRING"},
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
        "standard_of_care_confirmation": {
            "type": "OBJECT",
            "description": "Verification that Mako TKA standard of care was met",
            "properties": {
                "registration_before_cuts": {"type": "BOOLEAN"},
                "registration_before_cuts_justification": {"type": "STRING"},
                "haptic_boundaries_maintained": {"type": "BOOLEAN"},
                "haptic_boundaries_maintained_justification": {"type": "STRING"},
                "gap_balance_before_implantation": {"type": "BOOLEAN"},
                "gap_balance_before_implantation_justification": {"type": "STRING"},
                "trials_before_final": {"type": "BOOLEAN"},
                "trials_before_final_justification": {"type": "STRING"},
                "alignment_within_plan": {"type": "BOOLEAN"},
                "alignment_within_plan_justification": {"type": "STRING"},
            },
        },
        "phase_completeness": {
            "type": "OBJECT",
            "description": "Which procedural phases were completed",
            "properties": {
                "positioning_draping": {"type": "BOOLEAN"},
                "registration": {"type": "BOOLEAN"},
                "plan_review": {"type": "BOOLEAN"},
                "exposure": {"type": "BOOLEAN"},
                "femoral_bone_prep": {"type": "BOOLEAN"},
                "tibial_bone_prep": {"type": "BOOLEAN"},
                "gap_balancing": {"type": "BOOLEAN"},
                "trialing": {"type": "BOOLEAN"},
                "final_implantation": {"type": "BOOLEAN"},
                "patellar_resurfacing": {"type": "BOOLEAN"},
                "cement_technique": {"type": "BOOLEAN"},
                "final_rom_stability": {"type": "BOOLEAN"},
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
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the Mako TKA procedure including negative findings and standard of care confirmation"},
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
        "standard_of_care_confirmation",
        "billing_codes",
        "procedure_summary",
    ],
}
