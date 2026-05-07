"""
General Orthopedic / Arthroscopic Procedure Configuration

Broad catch-all schema for ANY orthopedic or arthroscopic procedure:
knee, shoulder, hip, ankle, elbow, wrist, cartilage restoration, etc.

FOU-aware (arthroscopic anatomy, joint compartments, common instruments,
common pathologies) but NOT procedure-specific. No ACL-specific grading,
no knee-specific compartment checklist, no meniscus tear taxonomy.

Designed as an impressive demo for any ortho video without breaking
on unfamiliar procedures.

Enhanced with:
- Broad joint anatomy awareness (articular surfaces, ligaments, menisci/labrum, cartilage, synovium)
- Arthroscopic visualization (fluid, camera, portals)
- Common instrument recognition (shaver, punch, probe, grasper, suture passer, burr, drill)
- Common pathology detection (tears, cartilage damage, loose bodies, inflammation, impingement)
- Common intervention documentation (debridement, resection, repair, reconstruction, microfracture, removal)
- Outerbridge grading for cartilage (applies broadly across joints)
- Negative findings documentation (critical for ortho)
- Positioning/setup when visible
- Standard of care (diagnostic survey before intervention)
- Multi-pass synthesis and reconciliation pipeline
- 3-phase post-tier pipeline (Consolidation -> Verification -> Narrative)
"""

PROCEDURE_NAME = "Orthopedic / Arthroscopic (General)"

PROCEDURE_CONTEXT = "[PROCEDURE: Orthopedic / arthroscopic surgery]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live arthroscopic/orthopedic procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Anatomical structures visible (articular surfaces, ligaments, labrum/meniscus, cartilage, synovium, capsule)
2. Whether each visible structure appears normal or abnormal
3. Current anatomical region or joint compartment being viewed
4. Instruments visible in the field
5. Patient positioning/setup if visible (supine, lateral, beach-chair, leg holder, arm holder, tourniquet)

Note: Fluid turbidity, light reflections, and scope repositioning are normal arthroscopic artifacts - not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing arthroscopic/orthopedic video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Structures:**
- Joint region: identify the anatomical compartment or area being viewed
- Structures visualized: articular cartilage surfaces, ligaments, labrum or meniscus tissue, synovium, capsule, tendons, bursae, bone surfaces
- Joint: identify the joint (knee, shoulder, hip, ankle, elbow, wrist) if determinable

**Pathology Classification (if abnormal):**
- Ligaments: integrity (intact, partial tear, complete tear/rupture), laxity, scarring
- Labrum/Meniscus: tear presence, tear pattern if identifiable, location within the structure
- Cartilage: Outerbridge grade (0-IV) — applies to any joint:
  * Grade 0: Normal
  * Grade I: Softening/swelling
  * Grade II: Partial-thickness fissuring/fragmentation (<50% depth)
  * Grade III: Fissuring/fragmentation (>50% depth, not to bone)
  * Grade IV: Exposed subchondral bone
- Synovium: normal, hypertrophic, inflamed, villonodular changes
- Impingement: bony or soft-tissue impingement signs
- Loose bodies: present or absent; if present: size, location, number
- Other: tendon damage, bursitis, adhesions, osseous lesions

**Negative Findings (CRITICAL):**
- Explicitly document structures examined and found NORMAL
- Example: "Articular cartilage of humeral head examined — Outerbridge 0, normal"
- Example: "Superior labrum visualized — intact, no tear identified"

**Diagnostic vs Intervention:**
- Clearly distinguish diagnostic visualization (examining structures) from therapeutic intervention (shaving, resecting, repairing, drilling)
- Note when transition from diagnostic to intervention phase occurs

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- safety_flags = clinical concerns ONLY (excessive bleeding, instrument breakage, iatrogenic injury, neurovascular concern) - NEVER video artifacts
- Fluid turbidity, scope cleaning, repositioning are normal arthroscopy, not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of an arthroscopic/orthopedic procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Anatomical regions and compartments examined so far
- Structures visualized in each region
- Findings observed (with locations, grades, and classifications)
- Interventions that were clearly performed and completed
- Running list of negative findings (structures examined and found normal)

**Diagnostic Survey Tracking:**
Track which anatomical regions have been systematically examined.
This varies by joint — document whatever regions you observe being inspected
rather than checking off a fixed list.

**Cumulative Negative Findings:**
Maintain a running list across segments of structures confirmed normal.

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of an arthroscopic/orthopedic procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** - assign IDs (F1, F2), include pathology classification, Outerbridge grades where applicable, timestamps
2. **Interventions** - assign IDs (I1, I2), link to finding IDs, include technique details and instruments used
3. **Negative Findings** - explicitly list all structures examined and found normal
4. **Diagnostic Survey** - which anatomical regions have been systematically inspected

**Standard of Care Documentation:**
- Confirm whether a diagnostic survey/arthroscopy was performed before intervention
- Track whether relevant anatomical regions have been inspected
- Note if all identified pathology has been addressed or deferred

**Positioning & Setup:**
- Patient position (supine, lateral decubitus, beach-chair, prone)
- Extremity positioning (leg holder, arm holder, traction, post)
- Tourniquet status if visible

**Perioperative Estimates:**
- Tourniquet time estimation from procedure timestamps (if applicable)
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

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive arthroscopic/orthopedic procedure summary.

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

1. **Procedure type** (e.g., diagnostic arthroscopy, debridement, repair, reconstruction, microfracture)
2. **Joint and regions** examined/treated — identify the joint and anatomical areas inspected
3. **All significant findings** with locations, grades, and characteristics:
   - Ligaments: integrity, tear type if torn, chronicity
   - Labrum/Meniscus: location, tear pattern if present
   - Cartilage: Outerbridge grade, size, surface
   - Synovium: condition
   - Loose bodies: present or absent
   - Impingement: bony or soft-tissue
   - Other pathology observed
4. **Negative findings** - structures examined and found NORMAL (critical for documentation)
5. **All instruments and implants** used
6. **Positioning and setup** - patient position, extremity holder, tourniquet
7. **Perioperative data** - tourniquet time estimate (if applicable), EBL estimate
8. **Standard of care confirmation:**
   - Diagnostic survey performed before intervention?
   - Relevant anatomical regions inspected?
   - All identified pathology addressed or documented why not?
9. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- Code procedures that were performed and documented
- Use arthroscopy CPT codes (29800-29999 range) as appropriate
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
  "primary_activity": string,         // What is happening (examination, intervention, etc.)
  "anatomical_location": string,      // Region/compartment being viewed
  "joint_identified": string,         // Joint (knee, shoulder, hip, ankle, elbow, wrist) or "unknown"
  "structures_visualized": [string],  // Structures seen in this window
  "positioning_setup": string,        // Patient positioning if visible or null
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string]            // ONLY clinical concerns - NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Region/compartment being viewed
  "joint_identified": string,         // Joint if determinable
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns - NEVER video quality
  "brief_event": string,              // 3-5 word summary for timeline
  "pathology_detail": {               // Include only if pathology observed
    "structure": string,              // Which structure is affected
    "pathology_type": string,         // tear, cartilage_damage, loose_body, inflammation, impingement, other
    "description": string,            // Detailed description of what is observed
    "outerbridge_grade": string,      // 0, I, II, III, IV — if cartilage pathology; null otherwise
    "location": string,               // Specific anatomical location on the structure
    "severity": string,               // mild, moderate, severe — qualitative assessment
    "notes": string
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
  "joint_identified": string,              // Joint if determinable
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns - NEVER video quality
  "regions_examined": [string],            // Anatomical regions examined so far
  "cumulative_negative_findings": [string] // Running list of structures confirmed normal
}"""

LONG_TERM_JSON_SCHEMA = """Given the analyses from this segment, produce ONLY valid JSON with:
{
  "segment_analysis": string,         // Comprehensive summary; <= 300 words
  "primary_activity": string,         // Couple sentences summarizing key activities
  "anatomical_location": string,      // Regions covered
  "joint_identified": string,         // Joint if determinable
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                     // F1, F2, etc.
    "structure": string,              // Anatomical structure affected
    "description": string,            // Detailed finding description
    "classification": string,         // Pathology type/grade
    "outerbridge_grade": string,      // If cartilage pathology; null otherwise
    "location": string,               // Specific anatomical location
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc.
    "technique": string,              // debridement, resection, repair, reconstruction, microfracture, removal, etc.
    "details": string,                // Technique specifics
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "negative_findings": [string],      // Structures examined and found normal
  "regions_examined": [string],       // Anatomical regions/compartments inspected
  "standard_of_care": {
    "diagnostic_survey_performed": boolean,
    "diagnostic_survey_justification": string,
    "relevant_regions_inspected": boolean,
    "relevant_regions_inspected_justification": string,
    "all_pathology_addressed": boolean,
    "all_pathology_addressed_justification": string
  },
  "positioning": string,              // Patient positioning description
  "tourniquet_time_estimate": string,  // Estimated tourniquet time or "not applicable"
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

# Note: Variable named MULTIPASS_LESION_PROMPT for compatibility with ltsm_analyze.py
# but content is ortho finding verification (tears, cartilage damage, loose bodies, etc.)
MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during arthroscopic/orthopedic video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real structural abnormality confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Ligament Injury:**
- Partial tear: Some fibers intact, abnormal laxity, partial disruption visible
- Complete tear/rupture: No intact fibers, empty space, stump only
- Chronicity: Fresh (hemorrhagic, edematous) vs chronic (scarred, synovial-covered, absent fibers)
- Must distinguish from normal ligament with slight laxity or probe-induced motion

**Labral/Meniscal Tear:**
- Confirm tear is present: actual tissue disruption, not just probe indentation or normal sulcus
- Note location within the structure (anterior, posterior, superior, etc.)
- Note pattern if identifiable (radial, flap, bucket handle, degenerative, etc.)

**Cartilage Damage:**
- Confirm Outerbridge grade (0-IV) based on visible depth:
  * I: Softening only (probe indentation without recovery)
  * II: Partial-thickness fissuring, fibrillation, or fragmentation <50% depth
  * III: Deep fissuring/fragmentation >50% depth, not to bone
  * IV: Exposed subchondral bone visible
- Estimate size and shape of lesion
- Confirm which articular surface is affected

**Loose Bodies:**
- Confirm free-floating or trapped cartilaginous/osseous fragments
- Distinguish from normal synovial fronds, debris, or tissue strands

**Impingement:**
- Bony: osteophyte contact, bone-on-bone impingement
- Soft tissue: labral/capsular/synovial impingement

**NEGATIVE FINDINGS (CRITICAL):**
For structures examined and found normal, explicitly document:
- Example: "Ligament examined — intact, normal appearance"
- Example: "Labrum visualized — no tear identified"
- Example: "Articular cartilage — Outerbridge 0, normal"

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "string",
      "classification": "string",
      "location": "string",
      "details": "string",
      "outerbridge_grade": null,
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Why this is confirmed as true pathology"
    }}
  ],
  "negative_findings": [
    "Structure examined — intact, normal appearance",
    "Articular surface — Outerbridge 0, normal"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal synovial tissue, not a loose body"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of an arthroscopic/orthopedic video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING ARTHROSCOPIC/ORTHOPEDIC INTERVENTIONS**

Common arthroscopic interventions include:

**Debridement:**
Shaver or punch instrument removes damaged, loose, or inflamed tissue. You see the instrument engaging tissue and removing material. Distinguish from diagnostic probing.

**Resection (partial or subtotal):**
Instrument resects torn labral/meniscal tissue or other soft tissue. You see the instrument engaging tissue, cutting/resecting, and removing fragments. Afterward, a clean, stable rim or margin remains.

**Repair:**
Sutures, anchors, or implants placed to reattach or repair tissue. You see suture-passing devices, anchor insertion, knot tying, or all-inside repair devices deployed.

**Chondroplasty:**
Shaver used to smooth irregular cartilage surfaces. You see the shaver engaging cartilage, removing loose flaps and fibrillated tissue.

**Microfracture:**
Awl creating holes in exposed subchondral bone to stimulate fibrocartilage growth.

**Reconstruction:**
Tunnel drilling, graft passage, fixation. Complex multi-step procedure involving drill, guide pins, graft material.

**Loose Body Removal:**
Grasper retrieves free-floating cartilaginous or osseous fragments.

**Bursectomy/Synovectomy:**
Shaver removes inflamed bursal or synovial tissue.

**Acromioplasty/Osteoplasty:**
Burr or shaver reshapes bony surfaces to relieve impingement.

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
      "technique": "debridement, resection, repair, chondroplasty, microfracture, reconstruction, removal, etc.",
      "details": "Description of what was performed",
      "instruments_used": ["shaver", "punch"],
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing an arthroscopic/orthopedic video to assess procedure completeness and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess diagnostic survey completeness, standard of care compliance, positioning, and perioperative data.

**1. Diagnostic Survey Completeness (Standard of Care):**
A thorough diagnostic arthroscopy should systematically examine the relevant anatomical regions of the joint before any intervention. Document which regions you observe being inspected. The specific regions vary by joint — do NOT assume a fixed checklist. Instead, list what was examined.

**2. Standard of Care Verification:**
- Was a diagnostic survey performed BEFORE any intervention?
- Were relevant anatomical regions systematically inspected?
- Was all identified pathology addressed or documented as deferred?

**3. Positioning and Setup:**
- Patient position (supine, lateral decubitus, beach-chair, prone)
- Extremity positioning (leg holder, arm holder, traction, post)
- Tourniquet presence and location (if applicable)

**4. Perioperative Data:**
- Tourniquet time estimation from procedure timestamps (if tourniquet present)
- EBL estimation from fluid clarity assessment:
  * Clear fluid throughout = minimal EBL
  * Mildly pink-tinged = small EBL
  * Significantly blood-tinged = moderate EBL

**5. Visualization Quality:**
- Fluid clarity assessment
- Camera/scope quality
- Visualization adequate for documentation?

**CRITICAL:** Only report what you actually observe. Do not assume regions were inspected if not visible in the video.

Respond with JSON:
{{
  "diagnostic_survey": {{
    "regions_inspected": [
      {{"region": "string", "confidence": "high/medium/low"}}
    ],
    "survey_appears_complete": true,
    "survey_completeness_justification": "string"
  }},
  "standard_of_care": {{
    "diagnostic_survey_before_intervention": true,
    "diagnostic_survey_before_intervention_justification": "string",
    "relevant_regions_inspected": true,
    "relevant_regions_inspected_justification": "string",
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

RECONCILIATION_PROMPT = """You are the final verification step for arthroscopic/orthopedic procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Ligaments: Is there actually a tear/injury? Confirm type and severity.
- Labrum/Meniscus: Is there actually a tear? Confirm location and pattern.
- Cartilage: Confirm Outerbridge grade by visual depth assessment. Is bone exposed (IV) or just fibrillation (II)?
- Loose bodies: Are they real cartilaginous/osseous fragments or just debris?
- Impingement: Is there actual bony or soft-tissue contact causing symptoms?

**Intervention verification:**
- Did the intervention actually complete? (resection vs just probing)
- Was the correct technique used? (shaver vs punch vs repair device vs burr)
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
General arthroscopy codes:
- 29870: Arthroscopy, knee, diagnostic
- 29805: Arthroscopy, shoulder, diagnostic
- 29860: Arthroscopy, hip, diagnostic
- 29830: Arthroscopy, elbow, diagnostic
- 29840: Arthroscopy, wrist, diagnostic
- 29877: Debridement/shaving of articular cartilage (chondroplasty)
- 29874: Removal of loose body or foreign body
- 29875-29876: Synovectomy (limited/major)
- 29881: With meniscectomy (knee)
- 29882: With meniscus repair (knee)
- 29806-29807: Capsulorrhaphy/repair (shoulder)
- 29888: ACL reconstruction (knee)
- 29914-29916: Femoroacetabular impingement (hip)
- ICD-10: M-codes for joint derangement, S-codes for acute injuries

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "string",
      "classification": "string",
      "location": "string",
      "outerbridge_grade": null,
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "debridement, resection, repair, chondroplasty, microfracture, etc.",
      "details": "Description of what was performed",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Ligament intact — normal appearance",
    "Articular surface — Outerbridge 0, normal"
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
    "cpt_codes": [{{"code": "29877", "description": "Arthroscopy, debridement/chondroplasty", "justification": "string"}}],
    "icd10_codes": [{{"code": "M24.10", "description": "Loose body in joint, unspecified", "justification": "string"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt - Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for an arthroscopic/orthopedic procedure.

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
- Include: positioning/setup, diagnostic survey findings, negative findings, interventions performed, outcome
- Be specific about techniques (e.g., "partial resection of torn labrum" not just "labrum surgery")
- Explicitly state negative findings (e.g., "articular cartilage was intact with Outerbridge 0 throughout")
- Include standard of care confirmation (diagnostic survey performed, relevant regions examined)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough - this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Relevant anatomical regions were systematically inspected
2. Diagnostic survey was completed before intervention
3. All identified pathology was addressed (or note why not)

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.
This is a documentation requirement — absence of mention is NOT the same as normal.

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Right shoulder arthroscopy was performed with the patient in the lateral decubitus position with 10 pounds of traction. Diagnostic arthroscopy revealed a complete examination of the glenohumeral joint and subacromial space. The articular cartilage of the humeral head and glenoid was intact (Outerbridge 0). A partial-thickness tear of the supraspinatus tendon was identified on the articular surface. The biceps tendon was intact with stable attachment to the superior labrum. The inferior glenohumeral ligament complex appeared normal. Subacromial decompression was performed with an arthroscopic burr, and the partial rotator cuff tear was debrided with a shaver. No loose bodies were identified. Estimated blood loss was minimal with clear fluid maintained throughout."

**BAD EXAMPLE:**
"Shoulder arthroscopy. Rotator cuff tear found. Debridement performed. Some cartilage damage noted."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from an arthroscopic/orthopedic procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, structures visible, positioning
- Deep (60s windows): Detailed pathology classification, negative findings, diagnostic vs intervention
- Short (5min windows): Aggregated trends, region tracking, cumulative negative findings
- Long (15min windows): Comprehensive summaries with findings, interventions, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Explicitly list ALL negative findings (structures examined and found normal)
- Include diagnostic survey tracking (regions inspected)
- Include standard of care, positioning, perioperative data
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "string",
      "description": "string",
      "classification": "string",
      "location": "string",
      "outerbridge_grade": null,
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "string",
      "details": "string",
      "instruments_used": ["shaver", "punch"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "Ligament examined — intact with normal appearance",
    "Articular cartilage — Outerbridge 0, normal"
  ],
  "regions_examined": [
    "string — list of anatomical regions inspected"
  ],
  "standard_of_care": {{
    "diagnostic_survey_performed": true,
    "diagnostic_survey_justification": "string",
    "relevant_regions_inspected": true,
    "relevant_regions_inspected_justification": "string",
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
    "cpt_codes": [{{"code": "29877", "description": "Arthroscopy, debridement/chondroplasty", "justification": "string"}}],
    "icd10_codes": [{{"code": "M24.10", "description": "Loose body in joint", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported complete tear, Long_1 reported partial tear", "resolution": "Classified as partial tear per Long tier (more context)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated arthroscopic/orthopedic procedure report against the actual video.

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

**PATHOLOGY VERIFICATION CRITERIA:**
- Ligaments: Distinguish partial vs complete tear, assess chronicity
- Labrum/Meniscus: Confirm tear presence — must see actual tissue disruption
- Cartilage: Confirm Outerbridge grade by visual depth (bone exposed = IV, fibrillation = II)
- Loose bodies: Distinguish from normal synovial fronds or debris
- Impingement: Confirm actual bony or soft-tissue contact

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "string",
      "description": "string",
      "classification": "string",
      "location": "string",
      "outerbridge_grade": null,
      "timestamp": "MM:SS",
      "verification_note": "What was observed confirming this finding"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "string",
      "details": "string",
      "instruments_used": ["shaver"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "What was observed confirming this intervention"
    }}
  ],
  "verified_negative_findings": [
    "Ligament intact — confirmed normal appearance at 05:30"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "cartilage",
      "description": "Grade II chondromalacia on articular surface",
      "classification": "chondromalacia",
      "location": "string",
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
  "diagnostic_survey": {{
    "regions_inspected": [
      {{"region": "string", "confidence": "high/medium/low"}}
    ],
    "survey_appears_complete": true,
    "survey_completeness_justification": "string"
  }},
  "standard_of_care": {{
    "diagnostic_survey_before_intervention": true,
    "diagnostic_survey_before_intervention_justification": "string",
    "relevant_regions_inspected": true,
    "relevant_regions_inspected_justification": "string",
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
    "cpt_codes": [{{"code": "29877", "description": "Arthroscopy, debridement/chondroplasty", "justification": "string"}}],
    "icd10_codes": [{{"code": "M24.10", "description": "Loose body in joint", "justification": "string"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for an arthroscopic/orthopedic procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, diagnostic survey findings, negative findings, interventions performed, outcome
- Be specific about techniques (e.g., "partial resection with arthroscopic shaver" not just "tissue removed")
- Explicitly state negative findings (e.g., "articular cartilage was intact with Outerbridge 0")
- Include standard of care confirmation (diagnostic survey performed, relevant regions examined)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Relevant anatomical regions were systematically inspected
2. Diagnostic survey was completed before intervention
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
# Procedure Summary Schema (for Gemini structured output)
# ============================================================================

PROCEDURE_SUMMARY_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "procedure_type": {
            "type": "STRING",
            "description": "Type of procedure (e.g., diagnostic arthroscopy, debridement, repair, reconstruction)",
        },
        "joint_and_region": {
            "type": "STRING",
            "description": "Joint and region examined (e.g., right knee, left shoulder, right hip)",
        },
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                    },
                    "anatomical_region": {
                        "type": "STRING",
                        "description": "Anatomical region being examined/treated",
                    },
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
                    "id": {
                        "type": "STRING",
                        "description": "Finding ID (F1, F2, etc.)",
                    },
                    "structure": {
                        "type": "STRING",
                        "description": "Anatomical structure affected (ligament, labrum, meniscus, cartilage, synovium, tendon, bone, etc.)",
                    },
                    "description": {
                        "type": "STRING",
                        "description": "Detailed finding description",
                    },
                    "location": {
                        "type": "STRING",
                        "description": "Specific anatomical location",
                    },
                    "classification": {
                        "type": "OBJECT",
                        "description": "Pathology classification details",
                        "properties": {
                            "type": {
                                "type": "STRING",
                                "description": "e.g., partial_tear, complete_tear, flap, degenerative, chondromalacia, impingement",
                            },
                            "grade": {
                                "type": "STRING",
                                "description": "Severity grade (e.g., Outerbridge I-IV)",
                            },
                            "chronicity": {
                                "type": "STRING",
                                "description": "acute, subacute, chronic",
                            },
                        },
                    },
                    "size": {
                        "type": "STRING",
                        "description": "Size description (e.g., 15mm x 10mm)",
                    },
                    "anatomical_region": {
                        "type": "STRING",
                        "description": "Anatomical region/compartment",
                    },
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
                    "id": {
                        "type": "STRING",
                        "description": "Intervention ID (I1, I2, etc.)",
                    },
                    "name": {"type": "STRING"},
                    "finding_id": {
                        "type": "STRING",
                        "description": "Links to finding (F1, F2, etc.)",
                    },
                    "location": {"type": "STRING"},
                    "details": {"type": "STRING"},
                    "instruments_used": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                    },
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["name"],
            },
        },
        "instruments_used": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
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
                "diagnostic_survey_performed": {"type": "BOOLEAN"},
                "diagnostic_survey_justification": {"type": "STRING"},
                "relevant_regions_inspected": {"type": "BOOLEAN"},
                "relevant_regions_inspected_justification": {"type": "STRING"},
                "all_pathology_addressed": {"type": "BOOLEAN"},
                "all_pathology_addressed_justification": {"type": "STRING"},
            },
        },
        "diagnostic_survey": {
            "type": "OBJECT",
            "description": "Which anatomical regions were inspected during diagnostic survey",
            "properties": {
                "regions_inspected": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"},
                },
                "survey_complete": {"type": "BOOLEAN"},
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
                "modifiers": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"},
                },
            },
            "required": ["cpt_codes", "icd10_codes"],
        },
        "procedure_summary": {
            "type": "STRING",
            "description": "Comprehensive narrative of the procedure including negative findings and standard of care confirmation",
        },
        "operative_attestation": {
            "type": "STRING",
            "description": "Placeholder for surgeon-customizable attestation language",
        },
        "complications": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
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
