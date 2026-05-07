"""
Orthopedic/Arthroscopic Procedure Configuration

Supports: knee arthroscopy, shoulder arthroscopy, hip arthroscopy, etc.

Enhanced with:
- Detailed pathology classification (ACL, meniscus, cartilage grading)
- Negative findings documentation
- Standard of care verification
- Multi-pass synthesis and reconciliation pipeline
- Positioning, tourniquet, and EBL documentation
"""

PROCEDURE_NAME = "Orthopedic Arthroscopy"

PROCEDURE_CONTEXT = "[PROCEDURE: Arthroscopic surgery]"

# ============================================================================
# Tier Prompts - Enhanced for Dr. Frantz feedback
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live arthroscopic procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Anatomical structures visible (ACL, PCL, meniscus, articular cartilage, synovium, fat pad, etc.)
2. Whether each visible structure appears normal or abnormal
3. Current joint compartment (medial, lateral, patellofemoral, intercondylar notch)
4. Instruments visible in the field
5. Patient positioning/setup if visible (supine, lateral, leg holder, tourniquet)

Note: Fluid turbidity, light reflections, and scope repositioning are normal - not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing arthroscopic video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Structures:**
- Joint compartment: medial, lateral, patellofemoral, intercondylar notch, suprapatellar pouch
- Structures visualized: ACL, PCL, medial meniscus, lateral meniscus, articular cartilage surfaces, synovium, fat pad, plica

**Pathology Classification (if abnormal):**
- ACL: tear type (partial/complete), chronicity markers (scarring, stump quality, synovial coverage), grade
- Meniscus: side (medial/lateral), tear type (radial, bucket handle, horizontal cleavage, longitudinal, complex, root, degenerative), exact location (anterior horn, body, posterior horn, root attachment)
- Cartilage: Outerbridge grade (0-IV), lesion size and shape description, compartment and condylar surface
  * Grade 0: Normal
  * Grade I: Softening/swelling
  * Grade II: Partial-thickness fissuring/fragmentation (<50% depth)
  * Grade III: Fissuring/fragmentation (>50% depth, not to bone)
  * Grade IV: Exposed subchondral bone
- Synovium: normal, hypertrophic, inflamed, presence of plica

**Negative Findings (CRITICAL):**
- Explicitly document structures examined and found NORMAL
- Example: "ACL intact with normal tension and fiber pattern"
- Example: "Medial meniscus posterior horn examined - no tear identified"

**Loose Bodies:** Present or absent. If present: size, location, number.

**Diagnostic vs Intervention:**
- Clearly distinguish diagnostic visualization (examining structures) from therapeutic intervention (shaving, resecting, repairing)
- Note when transition from diagnostic to intervention phase occurs

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- safety_flags = clinical concerns ONLY (excessive bleeding, instrument breakage, cartilage iatrogenic injury) - NEVER video artifacts
- Fluid turbidity, scope cleaning, repositioning are normal arthroscopy, not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of an arthroscopic procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Joint compartments examined so far
- Structures visualized in each compartment
- Findings observed (with locations, grades, and classifications)
- Interventions that were clearly performed and completed
- Running list of negative findings (structures examined and found normal)

**Compartment Completeness Tracking:**
Track which compartments have been systematically examined:
- Suprapatellar pouch
- Medial gutter
- Medial compartment (femoral condyle, tibial plateau, meniscus)
- Intercondylar notch (ACL, PCL)
- Lateral compartment (femoral condyle, tibial plateau, meniscus)
- Patellofemoral compartment
- Lateral gutter

**Cumulative Negative Findings:**
Maintain a running list across segments of structures confirmed normal.

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of an arthroscopic procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** - assign IDs (F1, F2), include pathology classification, Outerbridge grades, tear types, timestamps
2. **Interventions** - assign IDs (I1, I2), link to finding IDs, include technique details
3. **Negative Findings** - explicitly list all structures examined and found normal
4. **Compartment Completeness** - which compartments have been systematically inspected

**Standard of Care Documentation:**
- Confirm whether diagnostic arthroscopy was performed before intervention
- Track whether all compartments have been inspected
- Note if all identified pathology has been addressed

**Positioning & Setup:**
- Patient position (supine, lateral decubitus)
- Extremity positioning (leg holder, well-leg holder, post)
- Tourniquet status if visible

**Perioperative Estimates:**
- Tourniquet time estimation from procedure timestamps
- EBL estimation from visual assessment of fluid clarity

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (bleeding, instrument failure, iatrogenic injury) - NEVER video quality
- Generate billing codes only for completed procedures with timestamps
- Include negative findings - what was examined and found normal is as important as pathology

Billing code requirements:
- Generate ICD-10 and CPT codes only for procedures with sufficient documentary support
- Use appropriate arthroscopy CPT codes (29800-29999 range)
- Each code's justification should cite specific observations
- Prefer conservative coding when evidence for procedure completion is ambiguous"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive arthroscopic procedure summary.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. You also have tiered observations below as SUPPORTING CONTEXT ONLY.

--- SUPPORTING OBSERVATIONS (for reference) ---
{observation_context}
--- END OBSERVATIONS ---

**INSTRUCTIONS:**
1. Watch the video and generate a comprehensive summary
2. Use the observations above as supporting context to ensure completeness
3. Write a SINGLE cohesive narrative covering the ENTIRE {video_duration_formatted} procedure
4. Do not reference analysis segments or time windows - summarize the whole procedure as one

**Generate a comprehensive procedure summary with ALL of the following:**

1. **Procedure type** (e.g., diagnostic arthroscopy, meniscectomy, ACL reconstruction, chondroplasty)
2. **Joint and compartments** examined/treated - confirm ALL compartments inspected
3. **All significant findings** with locations, grades, and characteristics:
   - ACL/PCL: integrity, tear type if torn, chronicity
   - Meniscus: side, location, tear pattern
   - Cartilage: Outerbridge grade, size, compartment
   - Synovium: condition
   - Loose bodies: present or absent
4. **Negative findings** - structures examined and found NORMAL (critical for documentation)
5. **All instruments and implants** used
6. **Positioning and setup** - patient position, leg holder, tourniquet
7. **Perioperative data** - tourniquet time estimate, EBL estimate
8. **Standard of care confirmation:**
   - All compartments inspected (diagnostic arthroscopy complete)?
   - Diagnostic arthroscopy performed before intervention?
   - All identified pathology addressed?
9. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- Code procedures that were performed and documented
- Use specific arthroscopy CPT codes (29800-29999 range)
- Include laterality modifiers where applicable
- Each code should have justification citing specific observations

Write the procedure_summary as a flowing clinical narrative suitable for the medical record, NOT a concatenation of segment summaries.

Respond in JSON format matching the schema."""

# ============================================================================
# JSON Schema Instructions - Enhanced for ortho-specific documentation
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (examination, intervention, etc.)
  "anatomical_location": string,      // Compartment: medial, lateral, patellofemoral, intercondylar notch
  "structures_visualized": [string],  // Structures seen in this window (ACL, PCL, meniscus, cartilage, synovium, etc.)
  "positioning_setup": string,        // Patient positioning if visible (supine, leg holder, tourniquet) or null
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string]            // ONLY clinical concerns - NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Compartment: medial, lateral, patellofemoral, intercondylar notch
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns - NEVER video quality
  "brief_event": string,              // 3-5 word summary for timeline
  "pathology_detail": {               // Include only if pathology observed
    "acl": {
      "status": string,               // intact, partial_tear, complete_tear
      "chronicity": string,           // acute, subacute, chronic
      "stump_quality": string,        // good, poor, absent
      "notes": string
    },
    "meniscus": {
      "side": string,                 // medial, lateral
      "tear_type": string,            // radial, bucket_handle, horizontal, longitudinal, complex, root, degenerative
      "location": string,             // anterior_horn, body, posterior_horn, root
      "notes": string
    },
    "cartilage": {
      "outerbridge_grade": string,    // 0, I, II, III, IV
      "size_description": string,     // e.g., "15mm x 10mm"
      "compartment": string,          // medial_femoral_condyle, lateral_tibial_plateau, patella, trochlea, etc.
      "notes": string
    },
    "synovium": string,               // normal, hypertrophic, inflamed, plica_present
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
  "safety_flags": [string],                // ONLY clinical concerns - NEVER video quality
  "compartments_examined": [string],       // Compartments examined so far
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
    "structure": string,              // ACL, medial_meniscus, lateral_meniscus, cartilage, etc.
    "description": string,            // Detailed finding description
    "classification": string,         // Tear type, Outerbridge grade, etc.
    "location": string,               // Specific anatomical location
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc.
    "technique": string,              // meniscectomy, chondroplasty, debridement, repair, etc.
    "details": string,                // Technique specifics
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "negative_findings": [string],      // Structures examined and found normal
  "compartment_completeness": {
    "suprapatellar_pouch": boolean,
    "medial_gutter": boolean,
    "medial_compartment": boolean,
    "intercondylar_notch": boolean,
    "lateral_compartment": boolean,
    "patellofemoral": boolean,
    "lateral_gutter": boolean
  },
  "standard_of_care": {
    "all_compartments_inspected": boolean,
    "all_compartments_inspected_justification": string,
    "diagnostic_before_intervention": boolean,
    "diagnostic_before_intervention_justification": string,
    "all_pathology_addressed": boolean,
    "all_pathology_addressed_justification": string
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
# but content is ortho finding verification (ACL tears, meniscus tears, cartilage damage, etc.)
MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during arthroscopic video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real structural abnormality confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**ACL Tear:**
- Partial tear: Some fibers intact, abnormal laxity, partial disruption visible
- Complete tear: No intact fibers, empty intercondylar notch, stump only
- Chronicity: Fresh (hemorrhagic, edematous) vs chronic (scarred, synovial-covered stump, absent fibers)
- Must distinguish from normal ACL with slight laxity or probe-induced motion

**Meniscus Tear:**
- Confirm tear TYPE: radial, bucket handle, horizontal cleavage, longitudinal, complex, root, degenerative
- Confirm LOCATION: anterior horn, body, posterior horn, root attachment
- Confirm SIDE: medial or lateral
- Must see actual tissue disruption, not just probe indentation or normal sulcus

**Cartilage Damage:**
- Confirm Outerbridge grade (0-IV) based on visible depth:
  * I: Softening only (probe indentation without recovery)
  * II: Partial-thickness fissuring, fibrillation, or fragmentation <50% depth
  * III: Deep fissuring/fragmentation >50% depth, not to bone
  * IV: Exposed subchondral bone visible
- Estimate size and shape of lesion
- Confirm which compartment and condylar surface

**Loose Bodies:**
- Confirm free-floating or trapped cartilaginous/osseous fragments
- Distinguish from normal synovial fronds or debris

**NEGATIVE FINDINGS (CRITICAL):**
For structures examined and found normal, explicitly document:
- "ACL examined - intact, normal appearance"
- "Medial meniscus posterior horn probed - no tear"
- "Medial femoral condyle cartilage - Outerbridge 0, normal"

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "medial_meniscus",
      "classification": "bucket_handle_tear",
      "location": "posterior_horn",
      "details": "Complete bucket handle tear of medial meniscus posterior horn, displaced into intercondylar notch",
      "outerbridge_grade": null,
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Clear tissue disruption with displaced fragment visible"
    }}
  ],
  "negative_findings": [
    "ACL examined - intact with normal tension and fiber pattern",
    "Lateral meniscus examined - no tear identified",
    "Patellofemoral cartilage - Outerbridge 0, normal"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal synovial frond, not a loose body"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of an arthroscopic video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING ARTHROSCOPIC INTERVENTIONS**

Arthroscopic interventions include:

**Meniscectomy (partial or subtotal):**
Shaver or punch instrument resects torn meniscal tissue. You see the instrument engaging meniscal tissue, cutting/resecting, and removing fragments. Afterward, a smooth, stable meniscal rim remains. Distinguish from diagnostic probing.

**Meniscal Repair:**
Sutures or implants placed to repair a meniscal tear. You see suture-passing devices, knot tying, or all-inside repair devices deployed through the meniscus.

**Chondroplasty:**
Shaver used to smooth irregular cartilage surfaces. You see the shaver engaging cartilage, removing loose flaps and fibrillated tissue.

**Debridement:**
Removal of loose bodies, inflamed synovium, or damaged tissue using shaver, grasper, or punch instruments.

**ACL Reconstruction (if applicable):**
Tunnel drilling, graft passage, fixation. Complex multi-step procedure.

**Microfracture:**
Awl creating holes in exposed subchondral bone to stimulate fibrocartilage growth.

**Loose Body Removal:**
Grasper retrieves free-floating cartilaginous or osseous fragments.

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

**CRITICAL: Account for ALL tier detections - do not silently omit any.** If you cannot verify a detection, include it in unverified_detections with your observation.

---

Respond with JSON:
{{
  "interventions": [
    {{
      "id": "I1",
      "tier_detection_verified": true,
      "finding_id": "F1 or null",
      "technique": "partial_meniscectomy",
      "details": "Partial meniscectomy of posterior horn medial meniscus using arthroscopic shaver",
      "instruments_used": ["shaver", "arthroscopic punch"],
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "observation": "What you observed at this timestamp"
    }}
  ],
  "unverified_detections": [
    {{
      "tier_detection": "description from tier",
      "video_range": "MM:SS-MM:SS",
      "observation": "What you actually observed - why this detection could not be verified"
    }}
  ]
}}"""

MULTIPASS_QUALITY_PROMPT = """You are analyzing an arthroscopic video to assess procedure completeness and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess compartment completeness, standard of care compliance, positioning, and perioperative data.

**1. Compartment Completeness (Standard of Care):**
A complete diagnostic knee arthroscopy should systematically examine:
- Suprapatellar pouch (synovium, plica, suprapatellar fat pad)
- Medial gutter (synovium, medial plica)
- Medial compartment (medial femoral condyle, medial tibial plateau, medial meniscus)
- Intercondylar notch (ACL, PCL, ligamentum mucosum)
- Lateral compartment (lateral femoral condyle, lateral tibial plateau, lateral meniscus)
- Patellofemoral compartment (patella undersurface, trochlea)
- Lateral gutter (synovium)

For each compartment, indicate: inspected (true/false) and confidence level.

**2. Standard of Care Verification:**
- Was a complete diagnostic arthroscopy performed BEFORE any intervention?
- Were all compartments systematically inspected?
- Was all identified pathology addressed or documented as not addressed with reasoning?

**3. Positioning and Setup:**
- Patient position (supine, lateral decubitus)
- Extremity positioning (leg holder, post, well-leg holder)
- Tourniquet presence and location

**4. Perioperative Data:**
- Tourniquet time estimation from procedure timestamps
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
    "suprapatellar_pouch": {{"inspected": true, "confidence": "high"}},
    "medial_gutter": {{"inspected": true, "confidence": "medium"}},
    "medial_compartment": {{"inspected": true, "confidence": "high"}},
    "intercondylar_notch": {{"inspected": true, "confidence": "high"}},
    "lateral_compartment": {{"inspected": true, "confidence": "high"}},
    "patellofemoral": {{"inspected": true, "confidence": "high"}},
    "lateral_gutter": {{"inspected": false, "confidence": "low"}}
  }},
  "standard_of_care": {{
    "all_compartments_inspected": true,
    "all_compartments_inspected_justification": "All 7 compartments systematically examined",
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "Complete diagnostic exam seen before shaver introduced",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "Meniscal tear treated with partial meniscectomy, chondroplasty performed on cartilage lesion"
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg holder with lateral post",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "45 minutes",
    "ebl_estimate": "minimal - fluid clear throughout",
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
# Reconciliation Prompt - Focused verification of findings & interventions
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for arthroscopic procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- ACL: Is there actually a tear? What type? Confirm partial vs complete, chronicity.
- Meniscus: Is there actually a tear? Confirm type (radial, bucket handle, etc.), side, location.
- Cartilage: Confirm Outerbridge grade by visual depth assessment. Is bone exposed (IV) or just fibrillation (II)?
- Loose bodies: Are they real cartilaginous/osseous fragments or just debris?

**Intervention verification:**
- Did the intervention actually complete? (meniscectomy vs just probing)
- Was the correct technique used? (shaver vs punch vs repair device)
- Was the intervention on the correct structure/location?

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

**BILLING CODE GUIDANCE (Arthroscopy CPT 29800-29999):**
- 29881: Arthroscopy, knee, surgical; with meniscectomy
- 29880: Arthroscopy, knee, surgical; with meniscectomy (medial AND lateral)
- 29882: Arthroscopy, knee, surgical; with meniscus repair
- 29877: Arthroscopy, knee, surgical; debridement/shaving of articular cartilage (chondroplasty)
- 29874: Arthroscopy, knee, surgical; for removal of loose body or foreign body
- 29875: Arthroscopy, knee, surgical; synovectomy, limited
- 29876: Arthroscopy, knee, surgical; synovectomy, major
- 29870: Arthroscopy, knee, diagnostic
- 29888: Arthroscopically aided ACL repair/augmentation or reconstruction
- ICD-10: M23.x (internal derangement of knee), S83.x (meniscus tear), M17.x (osteoarthritis)

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "medial_meniscus",
      "classification": "bucket_handle_tear",
      "location": "posterior_horn",
      "outerbridge_grade": null,
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "partial_meniscectomy",
      "details": "Partial meniscectomy with arthroscopic shaver",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "ACL intact - normal tension and fiber pattern",
    "Lateral meniscus - no tear identified",
    "Patellofemoral cartilage - Outerbridge 0, normal"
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
    "cpt_codes": [{{"code": "29881", "description": "Arthroscopy, knee, surgical; with meniscectomy", "justification": "Partial meniscectomy of medial meniscus posterior horn confirmed"}}],
    "icd10_codes": [{{"code": "M23.321", "description": "Other meniscus derangements, medial meniscus, posterior horn, right knee", "justification": "Bucket handle tear of medial meniscus posterior horn confirmed on arthroscopic examination"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt - Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for an arthroscopic procedure.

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
- Include: positioning/setup, diagnostic arthroscopy findings, negative findings, interventions performed, outcome
- Be specific about techniques (e.g., "partial medial meniscectomy" not just "meniscus surgery")
- Explicitly state negative findings (e.g., "ACL was intact with normal tension")
- Include standard of care confirmation (all compartments examined, diagnostic before intervention)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough - this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. All compartments were systematically inspected
2. Diagnostic arthroscopy was completed before intervention
3. All identified pathology was addressed (or note why not)

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.
This is a documentation requirement - absence of mention is NOT the same as normal.

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Right knee arthroscopy was performed with the patient supine in a leg holder with tourniquet on the upper thigh. Diagnostic arthroscopy revealed a complete examination of all compartments. The ACL was intact with normal tension and fiber pattern. The PCL appeared normal. The lateral meniscus was intact without tear. A complex tear of the medial meniscus posterior horn was identified and treated with partial meniscectomy using an arthroscopic shaver. Outerbridge grade II changes were noted on the medial femoral condyle measuring approximately 15mm, treated with chondroplasty. The patellofemoral compartment showed grade I changes on the patella with normal-appearing trochlea. No loose bodies were identified. Tourniquet time was approximately 35 minutes with minimal estimated blood loss."

**BAD EXAMPLE:**
"Right knee arthroscopy. Medial meniscus tear found. Partial meniscectomy performed. Some cartilage damage noted."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation → Verification → Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from an arthroscopic procedure into a single canonical structured report.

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
- Include compartment completeness tracking
- Include standard of care, positioning, perioperative data
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "medial_meniscus",
      "description": "Bucket handle tear of medial meniscus posterior horn",
      "classification": "bucket_handle_tear",
      "location": "posterior_horn",
      "outerbridge_grade": null,
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "partial_meniscectomy",
      "details": "Partial meniscectomy using arthroscopic shaver",
      "instruments_used": ["shaver", "punch"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "ACL intact with normal tension and fiber pattern",
    "Lateral meniscus examined - no tear identified"
  ],
  "compartment_completeness": {{
    "suprapatellar_pouch": true,
    "medial_gutter": true,
    "medial_compartment": true,
    "intercondylar_notch": true,
    "lateral_compartment": true,
    "patellofemoral": true,
    "lateral_gutter": false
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
    "extremity_setup": "leg holder with lateral post",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "45 minutes",
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "instruments_detected": ["arthroscope", "probe", "shaver", "punch"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "29881", "description": "Arthroscopy, knee, surgical; with meniscectomy", "justification": "string"}}],
    "icd10_codes": [{{"code": "M23.321", "description": "Other meniscus derangements", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported complete ACL tear, Long_1 reported partial tear", "resolution": "Classified as partial tear per Long tier (more context)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated arthroscopic procedure report against the actual video.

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
3. Verify or reject - remember: instrument visibility is NOT intervention completion

**NEGATIVE FINDINGS VERIFICATION:**
- For each claimed negative finding, confirm the structure was actually examined
- Remove any that weren't actually visualized in the video

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**PATHOLOGY VERIFICATION CRITERIA:**
- ACL: Distinguish partial vs complete tear, chronicity (fresh vs chronic)
- Meniscus: Confirm tear type, side, location - must see actual tissue disruption
- Cartilage: Confirm Outerbridge grade by visual depth (bone exposed = IV, fibrillation = II)
- Loose bodies: Distinguish from normal synovial fronds or debris

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "medial_meniscus",
      "description": "Bucket handle tear confirmed",
      "classification": "bucket_handle_tear",
      "location": "posterior_horn",
      "outerbridge_grade": null,
      "timestamp": "MM:SS",
      "verification_note": "Clear tissue disruption with displaced fragment visible at reported timestamp"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "partial_meniscectomy",
      "details": "Partial meniscectomy with shaver confirmed",
      "instruments_used": ["shaver"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Shaver engaging and resecting meniscal tissue observed"
    }}
  ],
  "verified_negative_findings": [
    "ACL intact - confirmed normal tension and fiber pattern at 05:30"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "cartilage",
      "description": "Grade II chondromalacia on medial femoral condyle",
      "classification": "chondromalacia",
      "location": "medial_femoral_condyle",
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
    "suprapatellar_pouch": {{"inspected": true, "confidence": "high"}},
    "medial_gutter": {{"inspected": true, "confidence": "medium"}},
    "medial_compartment": {{"inspected": true, "confidence": "high"}},
    "intercondylar_notch": {{"inspected": true, "confidence": "high"}},
    "lateral_compartment": {{"inspected": true, "confidence": "high"}},
    "patellofemoral": {{"inspected": true, "confidence": "high"}},
    "lateral_gutter": {{"inspected": false, "confidence": "low"}}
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
    "extremity_setup": "leg holder",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "45 minutes",
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "29881", "description": "Arthroscopy, knee, surgical; with meniscectomy", "justification": "Verified partial meniscectomy of medial meniscus"}}],
    "icd10_codes": [{{"code": "M23.321", "description": "Other meniscus derangements, medial meniscus, posterior horn, right knee", "justification": "Bucket handle tear confirmed on arthroscopic examination"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for an arthroscopic procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, diagnostic arthroscopy findings, negative findings, interventions performed, outcome
- Be specific about techniques (e.g., "partial medial meniscectomy" not just "meniscus surgery")
- Explicitly state negative findings (e.g., "ACL was intact with normal tension")
- Include standard of care confirmation (all compartments examined, diagnostic before intervention)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough - this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. All compartments were systematically inspected
2. Diagnostic arthroscopy was completed before intervention
3. All identified pathology was addressed (or note why not)

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.

**CRITICAL: Trust the verified findings data.** Do not infer or assume interventions not listed.
Do not contradict the structured data.

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# Procedure Summary Schema (for Gemini structured output) - Enhanced
# ============================================================================

PROCEDURE_SUMMARY_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "procedure_type": {"type": "STRING", "description": "Type of procedure (e.g., knee arthroscopy, shoulder arthroscopy)"},
        "joint_and_region": {"type": "STRING", "description": "Joint and region examined (e.g., right knee, left shoulder)"},
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "compartment": {"type": "STRING", "description": "Joint compartment examined"},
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
                    "structure": {"type": "STRING", "description": "Anatomical structure (ACL, medial_meniscus, lateral_meniscus, cartilage, synovium, etc.)"},
                    "description": {"type": "STRING", "description": "Detailed finding description"},
                    "location": {"type": "STRING", "description": "Specific anatomical location"},
                    "classification": {
                        "type": "OBJECT",
                        "description": "Pathology classification details",
                        "properties": {
                            "type": {"type": "STRING", "description": "e.g., partial_tear, complete_tear, bucket_handle, radial, degenerative"},
                            "grade": {"type": "STRING", "description": "Severity grade (e.g., Outerbridge I-IV)"},
                            "chronicity": {"type": "STRING", "description": "acute, subacute, chronic"},
                        },
                    },
                    "size": {"type": "STRING", "description": "Size description (e.g., 15mm x 10mm)"},
                    "compartment": {"type": "STRING", "description": "Joint compartment"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },
        "negative_findings": {
            "type": "ARRAY",
            "description": "Structures examined and found normal - REQUIRED for complete documentation",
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
            "description": "Which compartments were inspected",
            "properties": {
                "suprapatellar_pouch": {"type": "BOOLEAN"},
                "medial_gutter": {"type": "BOOLEAN"},
                "medial_compartment": {"type": "BOOLEAN"},
                "intercondylar_notch": {"type": "BOOLEAN"},
                "lateral_compartment": {"type": "BOOLEAN"},
                "patellofemoral": {"type": "BOOLEAN"},
                "lateral_gutter": {"type": "BOOLEAN"},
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
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure including negative findings and standard of care confirmation"},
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
