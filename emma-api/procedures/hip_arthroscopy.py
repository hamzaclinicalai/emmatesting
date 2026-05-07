"""
Hip Arthroscopy Procedure Configuration

Supports: labral repair/reconstruction, FAI treatment (cam/pincer), femoroplasty,
acetabuloplasty, loose body removal, ligamentum teres procedures, capsular management,
synovectomy, cartilage procedures (microfracture, chondroplasty), iliopsoas release.

Enhanced with:
- Clock-face labral positioning (12=superior, 3=anterior, 6=inferior, 9=posterior)
- FAI classification (cam, pincer, mixed)
- Outerbridge/Beck cartilage grading (acetabular and femoral surfaces)
- Central vs peripheral compartment tracking
- Traction time monitoring
- Multi-pass synthesis and reconciliation pipeline
"""

PROCEDURE_NAME = "Hip Arthroscopy"

PROCEDURE_CONTEXT = "[PROCEDURE: Hip arthroscopy]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live hip arthroscopy.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Anatomical structures visible (labrum, acetabular cartilage, femoral head, ligamentum teres, capsule, synovium, etc.)
2. Whether each visible structure appears normal or abnormal
3. Current compartment (central compartment under traction, peripheral compartment at head-neck junction)
4. Instruments visible in the field
5. Patient positioning/setup if visible (supine or lateral, traction status)

Note: Fluid turbidity, light reflections, and scope repositioning are normal — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing hip arthroscopy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Structures:**
- Compartment: central (under traction — labrum, acetabular cartilage, femoral head, ligamentum teres, cotyloid fossa, transverse ligament) or peripheral (head-neck junction, medial synovial fold, zona orbicularis, capsule)
- Structures visualized: labrum, acetabular articular cartilage, femoral head articular surface, ligamentum teres, joint capsule, synovium

**Labral Pathology (if abnormal):**
- Tear location: clock-face position (12=superior, 3=anterior, 6=inferior, 9=posterior)
- Tear type: detachment (from acetabular rim), degeneration, intrasubstance, flap
- Labral quality: intact tissue suitable for repair vs degenerated/non-repairable

**FAI Morphology (if visible):**
- Cam lesion: anterosuperior head-neck junction, offset abnormality, bump morphology
- Pincer lesion: acetabular over-coverage, labral ossification, rim prominence
- Mixed: both cam and pincer features present

**Cartilage Assessment:**
- Acetabular cartilage: Outerbridge/Beck grading, wave sign, delamination
- Femoral head cartilage: Outerbridge grading, location of lesion
  * Grade 0: Normal
  * Grade I: Softening/swelling
  * Grade II: Partial-thickness fissuring/fragmentation (<50% depth)
  * Grade III: Fissuring/fragmentation (>50% depth, not to bone)
  * Grade IV: Exposed subchondral bone

**Negative Findings (CRITICAL):**
- Explicitly document structures examined and found NORMAL
- Example: "Labrum intact at 12-3 o'clock, no detachment or degeneration"
- Example: "Femoral head cartilage smooth and intact — Outerbridge 0"

**Loose Bodies:** Present or absent. If present: size, location, number.

**Ligamentum Teres:** Intact, partially torn, completely torn, or degenerated.

**Diagnostic vs Intervention:**
- Clearly distinguish diagnostic visualization from therapeutic intervention
- Note transition from central to peripheral compartment or vice versa

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- safety_flags = clinical concerns ONLY (excessive bleeding, instrument breakage, iatrogenic cartilage scuffing, traction-related concerns, fluid extravasation) — NEVER video artifacts
- Fluid turbidity, scope cleaning, repositioning are normal arthroscopy, not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a hip arthroscopy.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Compartments examined so far (central under traction, peripheral at head-neck junction)
- Structures visualized in each compartment
- Findings observed (with locations, grades, and classifications)
- Interventions that were clearly performed and completed
- Running list of negative findings (structures examined and found normal)

**Compartment & Region Completeness Tracking:**
Track which regions have been systematically examined:
- Central compartment (requires traction):
  - Anterior labrum (12-3 o'clock)
  - Superior labrum (11-1 o'clock)
  - Posterior labrum (9-11 o'clock)
  - Inferior labrum / transverse ligament (5-7 o'clock)
  - Acetabular articular cartilage (anterior, superior, posterior)
  - Femoral head articular surface
  - Ligamentum teres
  - Cotyloid fossa / pulvinar
- Peripheral compartment:
  - Anterosuperior head-neck junction (cam lesion zone)
  - Medial synovial fold
  - Zona orbicularis
  - Capsular reflection

**Cumulative Negative Findings:**
Maintain a running list across segments of structures confirmed normal.

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a hip arthroscopy.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** — assign IDs (F1, F2), include pathology classification, clock-face positions, Outerbridge/Beck grades, FAI type, timestamps
2. **Interventions** — assign IDs (I1, I2), link to finding IDs, include technique details
3. **Negative Findings** — explicitly list all structures examined and found normal
4. **Compartment Completeness** — which compartments/regions have been systematically inspected

**Standard of Care Documentation:**
- Confirm whether diagnostic arthroscopy of central compartment was performed before intervention
- Track whether both central and peripheral compartments have been inspected
- Note if all identified pathology has been addressed

**Positioning & Setup:**
- Patient position (supine or lateral decubitus)
- Traction status (applied, released, duration estimate)
- Portals used (anterolateral, modified anterior, posterolateral, DALA)

**Perioperative Estimates:**
- Traction time estimation from procedure timestamps (safety: monitor for neuropathy risk)
- EBL estimation from visual assessment of fluid clarity

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (bleeding, instrument failure, iatrogenic cartilage scuffing, traction concerns, fluid extravasation) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps
- Include negative findings — what was examined and found normal is as important as pathology

Billing code requirements:
- Generate ICD-10 and CPT codes only for procedures with sufficient documentary support
- Use appropriate hip arthroscopy CPT codes (29860-29916 range)
- Each code's justification should cite specific observations
- Prefer conservative coding when evidence for procedure completion is ambiguous"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive hip arthroscopy procedure summary.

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

1. **Procedure type** (e.g., diagnostic hip arthroscopy, labral repair, femoroplasty, acetabuloplasty)
2. **Compartments** examined/treated — central (under traction) and peripheral (head-neck junction)
3. **All significant findings** with locations, grades, and characteristics:
   - Labrum: clock-face location, tear type (detachment, degeneration, intrasubstance, flap)
   - FAI: cam (alpha angle if mentioned), pincer, mixed
   - Cartilage: Outerbridge/Beck grade, surface (acetabular vs femoral), size
   - Ligamentum teres: integrity
   - Loose bodies: present or absent
4. **Negative findings** — structures examined and found NORMAL (critical for documentation)
5. **All instruments and implants** used (suture anchors, burr, shaver, microfracture awl, etc.)
6. **Positioning and setup** — patient position, traction, portals
7. **Perioperative data** — traction time estimate, EBL estimate
8. **Standard of care confirmation:**
   - Central and peripheral compartments inspected?
   - Diagnostic arthroscopy performed before intervention?
   - All identified pathology addressed?
9. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- CPT: 29860 (diagnostic), 29861 (loose body removal), 29862 (debridement/shaving), 29863 (femoroplasty/treatment of cam-pincer), 29914 (labral repair), 29915 (acetabuloplasty), 29916 (labral reconstruction)
- ICD-10: M24.15 (loose body hip), M25.55 (hip pain), M16.x (hip OA), Q65.82 / M25.859 (cam/pincer morphology)
- Include laterality modifiers where applicable
- Each code should have justification citing specific observations

Write the procedure_summary as a flowing clinical narrative suitable for the medical record, NOT a concatenation of segment summaries.

Respond in JSON format matching the schema."""

# ============================================================================
# JSON Schema Instructions — Hip-specific
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (examination, intervention, etc.)
  "anatomical_location": string,      // Compartment: central, peripheral, or specific region
  "structures_visualized": [string],  // Structures seen (labrum, femoral head, acetabular cartilage, ligamentum teres, capsule, etc.)
  "positioning_setup": string,        // Patient positioning if visible (supine, lateral, traction status) or null
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string]            // ONLY clinical concerns — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Compartment: central, peripheral; clock-face position if labrum
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER video quality
  "brief_event": string,              // 3-5 word summary for timeline
  "pathology_detail": {               // Include only if pathology observed
    "labrum": {
      "status": string,               // intact, detached, degenerated, flap_tear, intrasubstance_tear
      "clock_face_location": string,  // e.g., "1-3 o'clock" (anterior), "12 o'clock" (superior)
      "tear_type": string,            // detachment, degeneration, intrasubstance, flap
      "quality": string,              // repairable, non-repairable, reconstructable
      "notes": string
    },
    "fai": {
      "type": string,                 // cam, pincer, mixed
      "cam_location": string,         // anterosuperior head-neck junction, etc.
      "pincer_features": string,      // rim prominence, labral ossification, over-coverage
      "notes": string
    },
    "cartilage": {
      "outerbridge_grade": string,    // 0, I, II, III, IV
      "surface": string,              // acetabular, femoral_head
      "size_description": string,     // e.g., "15mm x 10mm"
      "features": string,             // wave_sign, delamination, fibrillation, exposed_bone
      "notes": string
    },
    "ligamentum_teres": string,       // intact, partial_tear, complete_tear, degenerated
    "synovium": string,               // normal, hypertrophic, inflamed
    "other": string
  },
  "negative_findings": [string],      // Structures examined and found NORMAL
  "loose_bodies": string,             // "none" or description (size, location, number)
  "diagnostic_vs_intervention": string // "diagnostic", "intervention", or "transition"
}"""

SHORT_TERM_JSON_SCHEMA = """Given the deep thought analyses from the last ~5 minutes, produce ONLY valid JSON with:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "anatomical_location": string,           // Regions covered
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER video quality
  "compartments_examined": [string],       // Compartments/regions examined so far
  "cumulative_negative_findings": [string] // Running list of structures confirmed normal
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
    "structure": string,              // labrum, acetabular_cartilage, femoral_head_cartilage, ligamentum_teres, cam_lesion, pincer_lesion, loose_body, etc.
    "description": string,            // Detailed finding description
    "classification": string,         // Tear type, Outerbridge/Beck grade, FAI type, etc.
    "location": string,               // Clock-face position for labrum, compartment, specific surface
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc.
    "technique": string,              // labral_repair, labral_reconstruction, femoroplasty, acetabuloplasty, chondroplasty, microfracture, loose_body_removal, debridement, capsular_plication, synovectomy, iliopsoas_release, etc.
    "details": string,                // Technique specifics (number of anchors, burr type, etc.)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "negative_findings": [string],      // Structures examined and found normal
  "compartment_completeness": {
    "central_anterior_labrum": boolean,
    "central_superior_labrum": boolean,
    "central_posterior_labrum": boolean,
    "central_inferior_labrum_transverse_ligament": boolean,
    "central_acetabular_cartilage": boolean,
    "central_femoral_head": boolean,
    "central_ligamentum_teres": boolean,
    "central_cotyloid_fossa": boolean,
    "peripheral_head_neck_junction": boolean,
    "peripheral_medial_synovial_fold": boolean,
    "peripheral_capsule": boolean
  },
  "standard_of_care": {
    "all_compartments_inspected": boolean,
    "all_compartments_inspected_justification": string,
    "diagnostic_before_intervention": boolean,
    "diagnostic_before_intervention_justification": string,
    "all_pathology_addressed": boolean,
    "all_pathology_addressed_justification": string
  },
  "positioning": string,              // Patient positioning, traction status, portals
  "traction_time_estimate": string,   // Estimated traction time (safety tracking)
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

# Note: Variable named MULTIPASS_LESION_PROMPT for compatibility with ltsm_analyze.py
# but content is hip finding verification (labral tears, FAI, cartilage damage, etc.)
MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during hip arthroscopy video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real structural abnormality confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Labral Tear:**
- Detachment: labrum separated from acetabular rim, probe can pass beneath
- Degeneration: fraying, loss of normal triangular cross-section, discoloration
- Intrasubstance: internal disruption without surface break, may see cleft on probing
- Flap tear: displaced labral tissue creating a flap
- Location: clock-face position (12=superior, 3=anterior, 6=inferior, 9=posterior)
- Must distinguish from normal labral sulcus or chondrolabral junction

**FAI — Cam Lesion:**
- Abnormal bump/prominence at anterosuperior femoral head-neck junction
- Loss of normal head-neck offset (asphericity)
- May see associated cartilage damage at adjacent acetabular rim
- Must distinguish from normal anatomy — confirm abnormal offset

**FAI — Pincer Lesion:**
- Acetabular rim prominence or over-coverage
- Labral ossification or calcification at rim
- May see labral crush injury pattern
- Confirm by rim morphology, not just labral tear presence

**Cartilage Damage (Outerbridge/Beck):**
- Grade I: Softening only (probe indentation without recovery)
- Grade II: Partial-thickness fissuring, fibrillation, or fragmentation <50% depth
- Grade III: Deep fissuring/fragmentation >50% depth, not to bone
- Grade IV: Exposed subchondral bone visible
- Wave sign: carpet-like delamination of acetabular cartilage (pathognomonic for FAI)
- Specify surface: acetabular vs femoral head

**Ligamentum Teres:**
- Partial tear: some fibers intact, fraying
- Complete tear: no intact fibers, stump only
- Degeneration: hypertrophic, thickened, or fibrotic
- Distinguish from normal ligamentum teres laxity

**Loose Bodies:**
- Confirm free-floating or trapped cartilaginous/osseous fragments
- Distinguish from normal synovial fronds, debris, or pulvinar tissue

**NEGATIVE FINDINGS (CRITICAL):**
For structures examined and found normal, explicitly document:
- "Labrum intact 12-3 o'clock, no detachment or degeneration"
- "Femoral head cartilage smooth — Outerbridge 0"
- "Ligamentum teres intact with normal appearance"

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "labrum",
      "classification": "detachment",
      "location": "1-3 o'clock (anterior-superior)",
      "details": "Labral detachment from acetabular rim at 1-3 o'clock with intact labral tissue suitable for repair",
      "outerbridge_grade": null,
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Clear separation of labrum from rim, probe passes beneath"
    }}
  ],
  "negative_findings": [
    "Femoral head cartilage smooth and intact — Outerbridge 0",
    "Ligamentum teres intact with normal appearance",
    "Posterior labrum (9-11 o'clock) intact, no tear"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal chondrolabral junction, not a labral tear"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a hip arthroscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING HIP ARTHROSCOPIC INTERVENTIONS**

Hip arthroscopic interventions include:

**Labral Repair:**
Suture anchors placed into acetabular rim, sutures passed through labrum, labrum re-attached. You see anchor insertion, suture passing device engaging labral tissue, knot tying or knotless anchor deployment. Multiple anchors may be placed.

**Labral Reconstruction:**
Graft tissue (autograft or allograft) used to replace non-repairable labrum. You see graft preparation, anchor placement, graft fixation.

**Labral Debridement:**
Shaver or radiofrequency used to remove frayed or degenerated labral tissue that is not repairable.

**Femoroplasty (Cam Resection / Femoral Osteochondroplasty):**
Arthroscopic burr reshaping the femoral head-neck junction to restore normal offset. You see the burr engaging bone at the head-neck junction, removing the cam bump. Often performed in peripheral compartment.

**Acetabuloplasty (Pincer Resection / Acetabular Rim Trimming):**
Arthroscopic burr removing excess acetabular rim bone. Often the labrum is detached first, rim trimmed, then labrum repaired back.

**Chondroplasty:**
Shaver used to smooth irregular cartilage surfaces on acetabulum or femoral head.

**Microfracture:**
Awl creating holes in exposed subchondral bone to stimulate fibrocartilage growth.

**Loose Body Removal:**
Grasper retrieves free-floating fragments from the joint.

**Ligamentum Teres Debridement/Repair:**
Shaver or radiofrequency debrides torn or degenerated ligamentum teres. Repair with sutures if attempted.

**Capsular Plication / Closure:**
Sutures placed to tighten or close the joint capsule after capsulotomy. Prevents post-operative instability.

**Synovectomy:**
Shaver removes inflamed or hypertrophic synovium.

**Iliopsoas Release:**
Tendon released arthroscopically at the level of the labrum (transcapsular) or from peripheral compartment.

**CRITICAL DISTINCTION:**
- Diagnostic probing (touching/testing a structure with a probe) is NOT an intervention
- Instrument insertion/positioning is NOT an intervention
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
      "technique": "labral_repair",
      "details": "Labral repair with 3 suture anchors at 1-3 o'clock position",
      "instruments_used": ["suture anchor", "suture passer", "knot pusher"],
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a hip arthroscopy video to assess procedure completeness and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess compartment completeness, standard of care compliance, positioning, and perioperative data.

**1. Compartment & Region Completeness (Standard of Care):**
A complete diagnostic hip arthroscopy should systematically examine:

Central compartment (under traction):
- Anterior labrum (12-3 o'clock)
- Superior labrum (11-1 o'clock)
- Posterior labrum (9-11 o'clock)
- Inferior labrum and transverse ligament (5-7 o'clock)
- Acetabular articular cartilage (anterior, superior, posterior weight-bearing surfaces)
- Femoral head articular surface
- Ligamentum teres
- Cotyloid fossa / pulvinar

Peripheral compartment:
- Anterosuperior head-neck junction (cam lesion zone)
- Medial synovial fold
- Zona orbicularis
- Capsular reflection

For each region, indicate: inspected (true/false) and confidence level.

**2. Standard of Care Verification:**
- Was a complete diagnostic arthroscopy of the central compartment performed BEFORE intervention?
- Were both central and peripheral compartments inspected?
- Was all identified pathology addressed or documented as not addressed with reasoning?
- Was capsular management (closure/plication) performed after capsulotomy?

**3. Positioning and Setup:**
- Patient position (supine or lateral decubitus)
- Traction status and estimated traction time
- Portals used (anterolateral, modified anterior, posterolateral, DALA)
- Fluoroscopy use if visible

**4. Perioperative Data:**
- Traction time estimation from procedure timestamps (CRITICAL safety metric)
  * <2 hours generally safe
  * >2 hours increased neuropathy risk — should be flagged
- EBL estimation from fluid clarity assessment
  * Clear fluid throughout = minimal EBL
  * Mildly pink-tinged = small EBL
  * Significantly blood-tinged = moderate EBL

**5. Visualization Quality:**
- Fluid clarity assessment
- Camera/scope quality
- Visualization adequate for documentation?

**CRITICAL:** Only report what you actually observe. Do not assume compartments were inspected if not visible in the video.

Respond with JSON:
{{
  "compartment_completeness": {{
    "central_anterior_labrum": {{"inspected": true, "confidence": "high"}},
    "central_superior_labrum": {{"inspected": true, "confidence": "high"}},
    "central_posterior_labrum": {{"inspected": true, "confidence": "medium"}},
    "central_inferior_labrum_transverse_ligament": {{"inspected": false, "confidence": "low"}},
    "central_acetabular_cartilage": {{"inspected": true, "confidence": "high"}},
    "central_femoral_head": {{"inspected": true, "confidence": "high"}},
    "central_ligamentum_teres": {{"inspected": true, "confidence": "high"}},
    "central_cotyloid_fossa": {{"inspected": true, "confidence": "medium"}},
    "peripheral_head_neck_junction": {{"inspected": true, "confidence": "high"}},
    "peripheral_medial_synovial_fold": {{"inspected": false, "confidence": "low"}},
    "peripheral_capsule": {{"inspected": true, "confidence": "high"}}
  }},
  "standard_of_care": {{
    "all_compartments_inspected": true,
    "all_compartments_inspected_justification": "Both central and peripheral compartments systematically examined",
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "Complete diagnostic exam of central compartment seen before intervention commenced",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "Labral tear repaired, cam lesion resected, cartilage lesion treated",
    "capsular_management": "Capsular closure performed with sutures after capsulotomy"
  }},
  "positioning": {{
    "patient_position": "supine",
    "traction": "applied for central compartment, released for peripheral",
    "portals": ["anterolateral", "modified anterior"],
    "fluoroscopy": "used for portal placement"
  }},
  "perioperative": {{
    "traction_time_estimate": "75 minutes",
    "traction_safety_flag": false,
    "ebl_estimate": "minimal — fluid clear throughout",
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS"
  }},
  "visualization_quality": {{
    "fluid_clarity": "good",
    "camera_quality": "adequate",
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

RECONCILIATION_PROMPT = """You are the final verification step for hip arthroscopy procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- Use video position to seek to verify findings

---

**FINDINGS TO VERIFY**

The following findings were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Pathology Findings:**
{lesion_claims}

**Interventions:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm the finding or explain what you observe instead

**Pathology verification:**
- Labrum: Is there actually a tear? Confirm type (detachment, degeneration, intrasubstance, flap), clock-face location.
- FAI Cam: Is there actually an abnormal bump at head-neck junction? Confirm loss of offset.
- FAI Pincer: Is there rim prominence or over-coverage? Confirm rim morphology.
- Cartilage: Confirm Outerbridge/Beck grade by visual depth assessment. Is bone exposed (IV) or just fibrillation (II)? Wave sign/delamination?
- Ligamentum teres: Is it truly torn or just lax? Confirm partial vs complete tear.
- Loose bodies: Are they real fragments or just debris/synovial tissue?

**Intervention verification:**
- Did the intervention actually complete? (labral repair with anchors vs just probing the labrum)
- Was the correct technique used? (burr for femoroplasty vs shaver for debridement)
- Was the intervention on the correct structure/location?
- For labral repair: how many anchors placed?
- For femoroplasty: was adequate bone resected at head-neck junction?

**Negative findings verification:**
- For structures claimed as normal, do they indeed appear normal?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a finding is real but details are slightly off (e.g., grade II vs III), INCLUDE it with corrected details
- Only REJECT if the finding genuinely does not exist

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE (Hip Arthroscopy CPT):**
- 29860: Arthroscopy, hip, diagnostic
- 29861: Arthroscopy, hip, surgical; with removal of loose body or foreign body
- 29862: Arthroscopy, hip, surgical; with debridement/shaving of articular cartilage, chondroplasty
- 29863: Arthroscopy, hip, surgical; with femoroplasty (treatment of cam lesion)
- 29914: Arthroscopy, hip, surgical; with labral repair
- 29915: Arthroscopy, hip, surgical; with acetabuloplasty (treatment of pincer lesion)
- 29916: Arthroscopy, hip, surgical; with labral reconstruction
- ICD-10: M24.15 (loose body, hip), M25.55 (hip pain), M16.x (hip OA), Q65.82 / M25.859 (cam/pincer morphology)

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "labrum",
      "classification": "detachment",
      "location": "1-3 o'clock (anterior-superior)",
      "outerbridge_grade": null,
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "labral_repair",
      "details": "Labral repair with 3 suture anchors at 1-3 o'clock",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Femoral head cartilage smooth and intact — Outerbridge 0",
    "Ligamentum teres intact, normal appearance",
    "Posterior labrum (9-11 o'clock) intact, no tear"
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
    "cpt_codes": [{{"code": "29914", "description": "Arthroscopy, hip, surgical; with labral repair", "justification": "Labral repair with suture anchors at 1-3 o'clock confirmed"}}],
    "icd10_codes": [{{"code": "M25.55", "description": "Pain in hip", "justification": "Hip pain as indication for arthroscopic evaluation"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt — Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a hip arthroscopy procedure.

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
- Include: positioning/setup, traction, portals, diagnostic arthroscopy findings, negative findings, interventions performed, outcome
- Be specific about techniques (e.g., "labral repair with 3 suture anchors at 1-3 o'clock" not just "labral surgery")
- Explicitly state negative findings (e.g., "Ligamentum teres was intact with normal appearance")
- Include standard of care confirmation (both compartments examined, diagnostic before intervention)
- Include traction time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Both central and peripheral compartments were systematically inspected
2. Diagnostic arthroscopy was completed before intervention
3. All identified pathology was addressed (or note why not)
4. Capsular management was performed

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.
This is a documentation requirement — absence of mention is NOT the same as normal.

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Right hip arthroscopy was performed with the patient supine on a fracture table with traction applied. Anterolateral and modified anterior portals were established under fluoroscopic guidance. Diagnostic arthroscopy of the central compartment revealed a labral detachment from 1 to 3 o'clock with intact labral tissue suitable for repair. The acetabular articular cartilage showed Outerbridge grade II changes at the anterior-superior weight-bearing zone with early wave sign. The femoral head cartilage was smooth and intact. The ligamentum teres was intact with normal appearance. No loose bodies were identified. Traction was released and the peripheral compartment was entered, revealing a cam lesion at the anterosuperior head-neck junction. The labrum was repaired with 3 suture anchors, femoroplasty was performed with an arthroscopic burr to restore head-neck offset, and the capsule was closed with sutures. Traction time was approximately 60 minutes with minimal estimated blood loss."

**BAD EXAMPLE:**
"Hip arthroscopy. Labral tear found. Repair performed. Some cartilage damage noted."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a hip arthroscopy into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, structures visible, positioning
- Deep (60s windows): Detailed pathology classification, negative findings, diagnostic vs intervention
- Short (5min windows): Aggregated trends, compartment tracking, cumulative negative findings
- Long (15min windows): Comprehensive summaries with findings, interventions, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Explicitly list ALL negative findings (structures examined and found normal)
- Include compartment completeness tracking (central and peripheral)
- Include standard of care, positioning, traction data, perioperative data
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

**HIP-SPECIFIC NOTES:**
- Labral findings: use clock-face positions (12=superior, 3=anterior, 6=inferior, 9=posterior)
- FAI findings: specify cam, pincer, or mixed; note location
- Cartilage: specify surface (acetabular vs femoral head), use Outerbridge/Beck grades
- Track traction time as a safety metric

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "labrum",
      "description": "Labral detachment from acetabular rim at 1-3 o'clock (anterior-superior)",
      "classification": "detachment",
      "location": "1-3 o'clock (anterior-superior)",
      "outerbridge_grade": null,
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "labral_repair",
      "details": "Labral repair with 3 suture anchors at 1-3 o'clock",
      "instruments_used": ["suture anchor", "suture passer"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "Femoral head cartilage smooth and intact — Outerbridge 0",
    "Ligamentum teres intact with normal appearance",
    "Posterior labrum (9-11 o'clock) intact, no tear"
  ],
  "compartment_completeness": {{
    "central_anterior_labrum": true,
    "central_superior_labrum": true,
    "central_posterior_labrum": true,
    "central_inferior_labrum_transverse_ligament": false,
    "central_acetabular_cartilage": true,
    "central_femoral_head": true,
    "central_ligamentum_teres": true,
    "central_cotyloid_fossa": true,
    "peripheral_head_neck_junction": true,
    "peripheral_medial_synovial_fold": false,
    "peripheral_capsule": true
  }},
  "standard_of_care": {{
    "all_compartments_inspected": true,
    "all_compartments_inspected_justification": "string",
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "traction": "applied for central compartment, released for peripheral",
    "portals": ["anterolateral", "modified anterior"],
    "fluoroscopy": "used for portal placement"
  }},
  "perioperative": {{
    "traction_time_estimate": "60 minutes",
    "traction_safety_flag": false,
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "instruments_detected": ["arthroscope", "probe", "shaver", "burr", "suture anchor", "suture passer"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "29914", "description": "Arthroscopy, hip, surgical; with labral repair", "justification": "string"}}],
    "icd10_codes": [{{"code": "M25.55", "description": "Pain in hip", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported complete labral tear, Long_1 reported detachment", "resolution": "Classified as detachment per Long tier (more context)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated hip arthroscopy procedure report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. Either VERIFY (the finding exists) or REJECT (not seen / misidentified)
4. If verified but details need correction (e.g., grade II not III), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. Verify or reject — remember: instrument visibility is NOT intervention completion

**NEGATIVE FINDINGS VERIFICATION:**
- For each claimed negative finding, confirm the structure was actually examined
- Remove any that weren't actually visualized in the video

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**HIP-SPECIFIC PATHOLOGY VERIFICATION:**
- Labrum: Confirm tear type and clock-face position. Distinguish detachment from normal labral sulcus.
- FAI Cam: Confirm abnormal head-neck offset. Is the bump truly pathologic or normal variant?
- FAI Pincer: Confirm rim prominence. Distinguish from normal acetabular morphology.
- Cartilage: Confirm Outerbridge/Beck grade. Look for wave sign (delamination). Specify surface (acetabular vs femoral).
- Ligamentum teres: Confirm tear vs normal laxity.
- Loose bodies: Distinguish from synovial fronds or pulvinar tissue.

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "labrum",
      "description": "Labral detachment confirmed at 1-3 o'clock",
      "classification": "detachment",
      "location": "1-3 o'clock (anterior-superior)",
      "outerbridge_grade": null,
      "timestamp": "MM:SS",
      "verification_note": "Clear separation from rim, probe passes beneath labral tissue"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "labral_repair",
      "details": "Labral repair with 3 suture anchors confirmed",
      "instruments_used": ["suture anchor", "suture passer"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Anchor insertion and suture passage through labrum observed at each position"
    }}
  ],
  "verified_negative_findings": [
    "Femoral head cartilage smooth — Outerbridge 0 confirmed at 05:30",
    "Ligamentum teres intact — confirmed normal at 08:15"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "acetabular_cartilage",
      "description": "Grade II chondromalacia on anterior-superior acetabular cartilage",
      "classification": "chondromalacia",
      "location": "anterior-superior acetabulum",
      "outerbridge_grade": "II",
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
  "compartment_completeness": {{
    "central_anterior_labrum": {{"inspected": true, "confidence": "high"}},
    "central_superior_labrum": {{"inspected": true, "confidence": "high"}},
    "central_posterior_labrum": {{"inspected": true, "confidence": "medium"}},
    "central_inferior_labrum_transverse_ligament": {{"inspected": false, "confidence": "low"}},
    "central_acetabular_cartilage": {{"inspected": true, "confidence": "high"}},
    "central_femoral_head": {{"inspected": true, "confidence": "high"}},
    "central_ligamentum_teres": {{"inspected": true, "confidence": "high"}},
    "central_cotyloid_fossa": {{"inspected": true, "confidence": "medium"}},
    "peripheral_head_neck_junction": {{"inspected": true, "confidence": "high"}},
    "peripheral_medial_synovial_fold": {{"inspected": false, "confidence": "low"}},
    "peripheral_capsule": {{"inspected": true, "confidence": "high"}}
  }},
  "standard_of_care": {{
    "all_compartments_inspected": true,
    "all_compartments_inspected_justification": "string",
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "traction": "applied for central compartment",
    "portals": ["anterolateral", "modified anterior"],
    "fluoroscopy": "used for portal placement"
  }},
  "perioperative": {{
    "traction_time_estimate": "60 minutes",
    "traction_safety_flag": false,
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "29914", "description": "Arthroscopy, hip, surgical; with labral repair", "justification": "Verified labral repair with 3 suture anchors at 1-3 o'clock"}}],
    "icd10_codes": [{{"code": "M25.55", "description": "Pain in hip", "justification": "Hip pain as indication"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a hip arthroscopy procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, traction, portals, diagnostic arthroscopy findings, negative findings, interventions performed, capsular management, outcome
- Be specific about techniques (e.g., "labral repair with 3 suture anchors at 1-3 o'clock" not just "labral surgery")
- Explicitly state negative findings (e.g., "Ligamentum teres was intact with normal appearance")
- Include standard of care confirmation (central and peripheral compartments examined, diagnostic before intervention)
- Include traction time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Both central and peripheral compartments were systematically inspected
2. Diagnostic arthroscopy was completed before intervention
3. All identified pathology was addressed (or note why not)
4. Capsular management was performed

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (e.g., hip arthroscopy with labral repair and femoroplasty)"},
        "joint_and_region": {"type": "STRING", "description": "Joint and region examined (e.g., right hip, left hip)"},
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "compartment": {"type": "STRING", "description": "central (under traction) or peripheral"},
                },
                "required": ["phase_name", "start_time", "end_time"],
            },
        },
        "findings": {
            "type": "ARRAY",
            "description": "All pathology findings with detailed classification",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Finding ID (F1, F2, etc.)"},
                    "structure": {"type": "STRING", "description": "Anatomical structure (labrum, acetabular_cartilage, femoral_head_cartilage, ligamentum_teres, cam_lesion, pincer_lesion, loose_body, etc.)"},
                    "description": {"type": "STRING", "description": "Detailed finding description"},
                    "location": {"type": "STRING", "description": "Clock-face position for labrum, compartment, specific surface"},
                    "classification": {
                        "type": "OBJECT",
                        "description": "Pathology classification details",
                        "properties": {
                            "type": {"type": "STRING", "description": "e.g., detachment, degeneration, intrasubstance, flap, cam, pincer, mixed"},
                            "grade": {"type": "STRING", "description": "Severity grade (e.g., Outerbridge I-IV, Beck grade)"},
                            "chronicity": {"type": "STRING", "description": "acute, subacute, chronic"},
                        },
                    },
                    "size": {"type": "STRING", "description": "Size description (e.g., 15mm x 10mm)"},
                    "compartment": {"type": "STRING", "description": "central or peripheral"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },
        "negative_findings": {
            "type": "ARRAY",
            "description": "Structures examined and found normal — REQUIRED for complete documentation",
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
        "implants_devices": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "name": {"type": "STRING"},
                    "manufacturer": {"type": "STRING"},
                    "quantity": {"type": "INTEGER"},
                },
                "required": ["name"],
            },
        },
        "standard_of_care_confirmation": {
            "type": "OBJECT",
            "description": "Verification that standard of care was met",
            "properties": {
                "all_compartments_inspected": {"type": "BOOLEAN"},
                "all_compartments_inspected_justification": {"type": "STRING"},
                "diagnostic_before_intervention": {"type": "BOOLEAN"},
                "diagnostic_before_intervention_justification": {"type": "STRING"},
                "all_pathology_addressed": {"type": "BOOLEAN"},
                "all_pathology_addressed_justification": {"type": "STRING"},
            },
        },
        "compartment_completeness": {
            "type": "OBJECT",
            "description": "Which compartments/regions were inspected",
            "properties": {
                "central_anterior_labrum": {"type": "BOOLEAN"},
                "central_superior_labrum": {"type": "BOOLEAN"},
                "central_posterior_labrum": {"type": "BOOLEAN"},
                "central_inferior_labrum_transverse_ligament": {"type": "BOOLEAN"},
                "central_acetabular_cartilage": {"type": "BOOLEAN"},
                "central_femoral_head": {"type": "BOOLEAN"},
                "central_ligamentum_teres": {"type": "BOOLEAN"},
                "central_cotyloid_fossa": {"type": "BOOLEAN"},
                "peripheral_head_neck_junction": {"type": "BOOLEAN"},
                "peripheral_medial_synovial_fold": {"type": "BOOLEAN"},
                "peripheral_capsule": {"type": "BOOLEAN"},
            },
        },
        "positioning": {
            "type": "OBJECT",
            "description": "Patient positioning, traction, and portal setup",
            "properties": {
                "patient_position": {"type": "STRING"},
                "traction": {"type": "STRING"},
                "portals": {"type": "ARRAY", "items": {"type": "STRING"}},
                "fluoroscopy": {"type": "STRING"},
            },
        },
        "perioperative": {
            "type": "OBJECT",
            "description": "Perioperative data estimates",
            "properties": {
                "traction_time": {"type": "STRING"},
                "traction_safety_flag": {"type": "BOOLEAN"},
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
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure including negative findings and standard of care confirmation"},
        "operative_attestation": {"type": "STRING", "description": "Placeholder for surgeon-customizable attestation language"},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},
        "estimated_blood_loss": {"type": "STRING"},
        "traction_time": {"type": "STRING"},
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
