"""
Shoulder Arthroscopy Procedure Configuration

Supports: rotator cuff repair (partial/complete, single/double row, suture bridge),
labral repair (Bankart, SLAP, posterior labral), subacromial decompression/acromioplasty,
distal clavicle excision (Mumford), biceps tenodesis/tenotomy, capsular release/plication,
loose body removal, synovectomy.

Key quality metrics:
- Rotator cuff tear classification (Ellman partial, Cofield/DeOrio massive, Patte retraction, Goutallier fatty infiltration)
- Labral tear classification (clock-face position)
- Cartilage grading (Outerbridge on glenoid and humeral head)
- Portal placement documentation
- Anchor placement and fixation verification
- Nerve safety (axillary, suprascapular)
- Multi-pass synthesis and reconciliation pipeline
"""

PROCEDURE_NAME = "Shoulder Arthroscopy"

PROCEDURE_CONTEXT = "[PROCEDURE: Shoulder arthroscopy]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live shoulder arthroscopy.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative space (glenohumeral joint, subacromial space, AC joint)
2. Anatomical structures visible (rotator cuff, labrum, biceps tendon, glenoid, humeral head, ligaments, bursa, acromion)
3. Instruments visible in the field (shaver, burr, suture passer, anchor driver, cannula, probe, RF ablation)
4. Current portal being used (posterior, anterior, lateral, anterolateral, Neviaser, Port of Wilmington, posterolateral)
5. Patient positioning/setup if visible (lateral decubitus, beach chair, arm traction)

Note: Fluid turbidity, light reflections, and scope repositioning are normal — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing shoulder arthroscopy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Structures:**
- Operative space: glenohumeral joint, subacromial space, AC joint
- Glenohumeral structures: glenoid, humeral head, labrum (superior/anterior/posterior/inferior), articular cartilage
- Rotator cuff: supraspinatus, infraspinatus, subscapularis, teres minor — footprint, tendon quality, tear morphology
- Biceps tendon: long head, anchor at superior labrum, pulley system integrity
- Ligaments: SGHL, MGHL, IGHL (anterior band, posterior band, axillary pouch)
- Subacromial space: bursa, coracoacromial ligament, acromion undersurface, CA arch
- AC joint: distal clavicle, joint capsule

**Pathology Classification (if abnormal):**
- Rotator cuff tear:
  * Partial tear — Ellman classification: Grade I (<3mm depth), Grade II (3-6mm), Grade III (>6mm)
  * Articular-side vs bursal-side vs intrasubstance
  * Full-thickness — Cofield/DeOrio: small (<1cm), medium (1-3cm), large (3-5cm), massive (>5cm)
  * Retraction — Patte: Stage 1 (proximal to footprint), Stage 2 (to humeral head), Stage 3 (to glenoid)
  * Fatty infiltration — Goutallier: Grade 0-4 (if MRI context available)
- Labral tear:
  * Clock-face position: 12 o'clock (superior/SLAP), 1-3 (anterosuperior), 3-6 (Bankart/anterior-inferior), 6-9 (posterior-inferior), 9-12 (posterosuperior)
  * SLAP type: I (fraying), II (detachment), III (bucket handle), IV (extends into biceps)
  * Bankart: soft tissue vs bony (osseous defect on glenoid rim)
- Cartilage: Outerbridge grade (0-IV) on glenoid face and humeral head
- Impingement: subacromial (extrinsic), internal/posterosuperior (contact between cuff and posterosuperior labrum)

**Negative Findings (CRITICAL):**
- Explicitly document structures examined and found NORMAL
- Example: "Subscapularis intact with normal footprint insertion"
- Example: "Anterior labrum examined from 3 to 6 o'clock — no detachment"
- Example: "Biceps anchor stable, no SLAP lesion"

**Loose Bodies:** Present or absent. If present: size, location, number.

**Diagnostic vs Intervention:**
- Clearly distinguish diagnostic visualization (examining structures) from therapeutic intervention (repair, debridement, decompression)
- Note when transition from diagnostic to intervention phase occurs

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- safety_flags = clinical concerns ONLY (axillary nerve risk during inferior capsule work, suprascapular nerve at spinoglenoid notch, anchor pullout/failure, excessive bone removal during acromioplasty, cartilage iatrogenic injury) — NEVER video artifacts
- Fluid turbidity, scope cleaning, repositioning are normal arthroscopy, not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a shoulder arthroscopy.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative spaces examined so far (glenohumeral, subacromial, AC joint)
- Structures visualized in each space
- Findings observed (with locations, grades, and classifications)
- Interventions that were clearly performed and completed
- Running list of negative findings (structures examined and found normal)

**Glenohumeral Completeness Tracking:**
Track which structures/regions have been systematically examined:
- Superior labrum and biceps anchor (12 o'clock)
- Anterior labrum and IGHL (3-6 o'clock)
- Posterior labrum (6-9 o'clock)
- Posterosuperior labrum (9-12 o'clock)
- Subscapularis and anterior capsule
- Supraspinatus footprint (articular side)
- Infraspinatus / teres minor (posterior cuff)
- Glenoid articular cartilage
- Humeral head articular cartilage
- Axillary pouch / inferior capsule
- Bare area of humeral head (normal variant)

**Subacromial Completeness Tracking:**
- Bursal surface of rotator cuff
- Subacromial bursa
- Coracoacromial ligament
- Acromion undersurface
- AC joint (if visualized)

**Cumulative Negative Findings:**
Maintain a running list across segments of structures confirmed normal.

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a shoulder arthroscopy.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** — assign IDs (F1, F2), include pathology classification, Ellman/Cofield grades, SLAP/Bankart type, Outerbridge grades, clock-face positions, timestamps
2. **Interventions** — assign IDs (I1, I2), link to finding IDs, include technique details (single row, double row, suture bridge, knotless anchor, etc.)
3. **Negative Findings** — explicitly list all structures examined and found normal
4. **Completeness** — which glenohumeral and subacromial structures have been systematically inspected

**Rotator Cuff Tear Classification (use when applicable):**
- Partial tear — Ellman: Grade I (<3mm), Grade II (3-6mm), Grade III (>6mm); side: articular, bursal, intrasubstance
- Full-thickness — Cofield/DeOrio: small (<1cm), medium (1-3cm), large (3-5cm), massive (>5cm)
- Retraction — Patte: Stage 1 (proximal to footprint), Stage 2 (to humeral head), Stage 3 (to glenoid)
- Fatty infiltration — Goutallier: Grade 0-4 (if MRI context)

**Labral Tear Classification:**
- Clock-face documentation (12 = superior, 3 = anterior, 6 = inferior, 9 = posterior)
- SLAP type I-IV
- Bankart: soft tissue vs bony (with glenoid bone loss estimate if visible)

**Standard of Care Documentation:**
- Confirm whether diagnostic arthroscopy was performed before intervention
- Track whether all glenohumeral and subacromial structures have been inspected
- Note if all identified pathology has been addressed

**Positioning & Setup:**
- Patient position (beach chair, lateral decubitus)
- Arm positioning (traction, arm holder, spider limb positioner)
- Portals established (posterior, anterior, lateral, anterolateral, Neviaser, Port of Wilmington, posterolateral)

**Perioperative Estimates:**
- Procedure time estimation from timestamps
- EBL estimation from visual assessment of fluid clarity

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (nerve injury risk, anchor failure, excessive bone removal, iatrogenic cartilage injury) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps
- Include negative findings — what was examined and found normal is as important as pathology

Billing code requirements:
- CPT: 29806 (capsulorrhaphy), 29807 (SLAP repair), 29819 (removal loose body), 29820/29821 (synovectomy), 29822/29823 (debridement), 29824 (distal clavicle excision), 29826 (subacromial decompression), 29827 (rotator cuff repair), 29828 (biceps tenodesis)
- ICD-10: M75.1x (rotator cuff tear), S43.4x (labral tear), M75.4x (impingement), M19.01x (shoulder OA)
- Each code's justification should cite specific observations
- Prefer conservative coding when evidence for procedure completion is ambiguous"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive shoulder arthroscopy procedure summary.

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

1. **Procedure type** (e.g., rotator cuff repair, labral repair, subacromial decompression, biceps tenodesis)
2. **Operative spaces** examined/treated — glenohumeral joint, subacromial space, AC joint
3. **All significant findings** with locations, grades, and characteristics:
   - Rotator cuff: tear type (partial/full), Ellman/Cofield classification, retraction (Patte), tendon involved
   - Labrum: clock-face position, SLAP type, Bankart type, bone loss
   - Biceps: tendon condition, anchor stability, pulley integrity
   - Cartilage: Outerbridge grade, location (glenoid vs humeral head)
   - Ligaments: SGHL, MGHL, IGHL condition
   - Impingement: subacromial, internal
4. **Negative findings** — structures examined and found NORMAL (critical for documentation)
5. **All instruments and implants** used (suture anchors, knotless anchors, suture passers, shavers, burrs)
6. **Positioning and setup** — patient position, arm traction/holder, portals used
7. **Repair construct details** (if applicable) — single row, double row, suture bridge, anchor type, knot configuration
8. **Standard of care confirmation:**
   - All glenohumeral structures inspected (diagnostic arthroscopy complete)?
   - Diagnostic arthroscopy performed before intervention?
   - All identified pathology addressed?
9. **Accurate CPT and ICD-10 billing codes** based on documented procedures
   - CPT: 29806, 29807, 29819, 29820/29821, 29822/29823, 29824, 29826, 29827, 29828
   - ICD-10: M75.1x, S43.4x, M75.4x, M19.01x

**Billing codes:**
- Code procedures that were performed and documented
- Use specific shoulder arthroscopy CPT codes
- Include laterality modifiers where applicable
- Each code should have justification citing specific observations

Write the procedure_summary as a flowing clinical narrative suitable for the medical record, NOT a concatenation of segment summaries.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during shoulder arthroscopy video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real structural abnormality confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Rotator Cuff Tear:**
- Partial tear: Visible fiber disruption on articular or bursal surface; classify Ellman grade (I: <3mm, II: 3-6mm, III: >6mm)
- Full-thickness tear: Complete disruption through tendon; classify Cofield size (small <1cm, medium 1-3cm, large 3-5cm, massive >5cm)
- Confirm which tendon(s): supraspinatus, infraspinatus, subscapularis, teres minor
- Assess retraction: Patte Stage 1 (proximal to footprint), Stage 2 (to humeral head), Stage 3 (to glenoid)
- Must distinguish from normal cuff insertion, bare area, or probe-induced deformation

**Labral Tear:**
- Confirm clock-face position (12 = superior, 3 = anterior, 6 = inferior, 9 = posterior)
- SLAP: Type I (fraying), Type II (detachment of biceps anchor), Type III (bucket handle), Type IV (extends into biceps)
- Bankart: soft tissue detachment vs bony Bankart (glenoid rim fracture/erosion)
- Must see actual tissue disruption or detachment, not just probe displacement or normal sulcus
- Distinguish sublabral recess (normal variant at 11-1 o'clock) from SLAP II

**Cartilage Damage:**
- Confirm Outerbridge grade (0-IV) on glenoid face and humeral head:
  * Grade 0: Normal
  * Grade I: Softening/swelling (probe indentation)
  * Grade II: Partial-thickness fissuring/fragmentation (<50% depth)
  * Grade III: Fissuring/fragmentation (>50% depth, not to bone)
  * Grade IV: Exposed subchondral bone
- Note: bare area of humeral head (posterolateral, near rotator cuff insertion) is a NORMAL variant, not cartilage damage

**Biceps Tendon:**
- Long head: intact, partial tear, complete rupture, subluxation/dislocation from groove
- Anchor: stable vs detached (SLAP)
- Pulley: intact vs torn (SGHL/subscapularis leading edge)

**Impingement:**
- Subacromial: bursal hypertrophy, coracoacromial ligament fraying, acromial spurring
- Internal: posterosuperior labral fraying, partial articular-side cuff tear (PASTA lesion)

**NEGATIVE FINDINGS (CRITICAL):**
For structures examined and found normal, explicitly document:
- "Subscapularis intact with normal comma sign and footprint"
- "Anterior labrum 3-6 o'clock examined — no Bankart lesion"
- "Biceps anchor stable at superior glenoid — no SLAP lesion"
- "Glenoid cartilage Outerbridge 0 — normal"

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "supraspinatus",
      "classification": "full_thickness_tear",
      "location": "anterior_supraspinatus_footprint",
      "details": "Full-thickness tear of supraspinatus, 2cm Cofield medium, Patte Stage 1 retraction",
      "ellman_grade": null,
      "cofield_size": "medium",
      "patte_stage": 1,
      "outerbridge_grade": null,
      "clock_face_position": null,
      "slap_type": null,
      "bankart_type": null,
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Clear full-thickness disruption with visible footprint exposure and minimal retraction"
    }}
  ],
  "negative_findings": [
    "Subscapularis intact — normal footprint and comma sign",
    "Anterior labrum 3-6 o'clock examined — no Bankart lesion",
    "Biceps anchor stable — no SLAP lesion",
    "Glenoid cartilage Outerbridge 0"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Bare area of humeral head — normal variant, not cartilage loss"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a shoulder arthroscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING SHOULDER ARTHROSCOPY INTERVENTIONS**

**Rotator Cuff Repair:**
- Footprint preparation: shaver/burr on greater tuberosity to create bleeding bone bed
- Anchor placement: drill hole, anchor insertion, tug test for fixation
- Suture passing: suture passer (Scorpion, Cleverhook, Lasso, etc.) through tendon
- Knot tying or knotless fixation: sutures tied or tensioned through knotless construct
- Repair configuration: single row (anchors in one line), double row (medial + lateral row), suture bridge (medial anchors with sutures crossing over footprint to lateral knotless anchors)
- Must see actual repair construct completion, not just anchor placement alone

**Labral Repair (Bankart / SLAP):**
- Labral mobilization: elevator/rasp to free labrum from glenoid neck
- Glenoid rim preparation: rasp/burr to decorticate for healing
- Anchor placement on glenoid rim at clock-face positions
- Suture passage through labrum
- Knot tying to reduce labrum to glenoid face
- Count anchors placed and document clock-face positions

**Subacromial Decompression / Acromioplasty:**
- Bursectomy: shaver removing inflamed bursal tissue in subacromial space
- Acromioplasty: burr resecting inferior acromion to create flat undersurface
- Coracoacromial ligament release: RF ablation or shaver division of CA ligament
- Must see progressive bone removal (acromioplasty) or tissue resection (bursectomy)

**Distal Clavicle Excision (Mumford):**
- Burr resecting distal clavicle through subacromial or direct approach
- Must see progressive bone removal from distal clavicle

**Biceps Tenodesis / Tenotomy:**
- Tenotomy: cutting biceps tendon at its anchor (scissors, RF, or shaver)
- Tenodesis: biceps secured in bicipital groove or subpectoral with anchor/screw after tenotomy at anchor

**Capsular Release / Plication:**
- Release: RF ablation or scissors dividing capsular tissue (e.g., rotator interval, inferior capsule for frozen shoulder)
- Plication: sutures placed to tighten redundant capsule

**Loose Body Removal:**
- Grasper retrieves free-floating cartilaginous or osseous fragments

**Synovectomy:**
- Shaver removing hypertrophic/inflamed synovium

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
      "technique": "rotator_cuff_repair_double_row",
      "details": "Double-row suture bridge repair of supraspinatus — 2 medial anchors, 2 lateral knotless anchors",
      "instruments_used": ["suture_anchor", "suture_passer", "knot_pusher"],
      "anchor_count": 4,
      "anchor_positions": "2 medial row at footprint margin, 2 lateral row knotless",
      "repair_configuration": "suture_bridge",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a shoulder arthroscopy video to assess procedure completeness and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess glenohumeral/subacromial completeness, standard of care compliance, repair construct quality, positioning, and safety.

**1. Glenohumeral Completeness (Standard of Care):**
A complete diagnostic shoulder arthroscopy should systematically examine:
- Superior labrum and biceps anchor (11-1 o'clock)
- Anterior labrum and capsule (1-6 o'clock, including IGHL)
- Posterior labrum (6-9 o'clock)
- Posterosuperior labrum (9-11 o'clock)
- Subscapularis tendon and anterior capsule
- Supraspinatus (articular surface, from glenohumeral side)
- Infraspinatus / teres minor (posterior cuff)
- Biceps tendon — long head, pulley system
- Glenoid articular cartilage
- Humeral head articular cartilage
- Axillary pouch and inferior capsule
- SGHL, MGHL, IGHL

For each structure, indicate: inspected (true/false) and confidence level.

**2. Subacromial Space Completeness:**
- Bursal surface of rotator cuff
- Subacromial bursa condition
- Coracoacromial ligament
- Acromion undersurface (morphology: flat/curved/hooked)
- AC joint (if visualized)

**3. Repair Construct Quality (if repair performed):**
- Anchor fixation: pull test performed, anchors seated flush
- Suture configuration: mattress, simple, suture bridge
- Tissue quality: good purchase, friable tendon
- Footprint coverage: complete, partial, gap present
- Knot security / knotless tension

**4. Standard of Care Verification:**
- Was a complete diagnostic arthroscopy performed BEFORE any intervention?
- Were all glenohumeral structures systematically inspected?
- Was all identified pathology addressed or documented as not addressed with reasoning?

**5. Positioning and Setup:**
- Patient position (beach chair, lateral decubitus)
- Arm positioning (traction with pounds, arm holder, spider limb positioner)
- Portals established (posterior, anterior, lateral, anterolateral, Neviaser, Port of Wilmington, posterolateral)

**6. Safety Assessment:**
- Axillary nerve: any work near inferior capsule (3-6 o'clock)
- Suprascapular nerve: any work near spinoglenoid notch or posterior portal
- Anchor placement: no proud anchors, no intra-articular penetration
- Acromioplasty: adequate but not excessive bone removal
- No iatrogenic cartilage or tendon injury

**7. Perioperative Data:**
- Procedure time estimation from timestamps
- EBL estimation from fluid clarity
  * Clear fluid throughout = minimal EBL
  * Mildly pink-tinged = small EBL
  * Significantly blood-tinged = moderate EBL

**CRITICAL:** Only report what you actually observe. Do not assume structures were inspected if not visible in the video.

Respond with JSON:
{{
  "glenohumeral_completeness": {{
    "superior_labrum_biceps_anchor": {{"inspected": true, "confidence": "high"}},
    "anterior_labrum_capsule": {{"inspected": true, "confidence": "high"}},
    "posterior_labrum": {{"inspected": true, "confidence": "medium"}},
    "posterosuperior_labrum": {{"inspected": true, "confidence": "medium"}},
    "subscapularis": {{"inspected": true, "confidence": "high"}},
    "supraspinatus_articular": {{"inspected": true, "confidence": "high"}},
    "infraspinatus_teres_minor": {{"inspected": true, "confidence": "medium"}},
    "biceps_tendon": {{"inspected": true, "confidence": "high"}},
    "glenoid_cartilage": {{"inspected": true, "confidence": "high"}},
    "humeral_head_cartilage": {{"inspected": true, "confidence": "high"}},
    "axillary_pouch": {{"inspected": true, "confidence": "medium"}},
    "ligaments_sghl_mghl_ighl": {{"inspected": true, "confidence": "medium"}}
  }},
  "subacromial_completeness": {{
    "bursal_cuff_surface": {{"inspected": true, "confidence": "high"}},
    "subacromial_bursa": {{"inspected": true, "confidence": "high"}},
    "coracoacromial_ligament": {{"inspected": true, "confidence": "medium"}},
    "acromion_undersurface": {{"inspected": true, "confidence": "high"}},
    "ac_joint": {{"inspected": false, "confidence": "low"}}
  }},
  "repair_construct_quality": {{
    "anchors_seated_flush": true,
    "pull_test_performed": true,
    "suture_configuration": "suture_bridge",
    "tissue_quality": "good_purchase",
    "footprint_coverage": "complete",
    "knot_security": "adequate",
    "notes": "Double-row suture bridge with complete footprint coverage"
  }},
  "standard_of_care": {{
    "all_structures_inspected": true,
    "all_structures_inspected_justification": "Complete glenohumeral and subacromial diagnostic examination",
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "Full diagnostic scope before switching to subacromial space for repair",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "Rotator cuff tear repaired, biceps tenotomy performed for anchor fraying"
  }},
  "positioning": {{
    "patient_position": "beach_chair",
    "arm_setup": "spider_limb_positioner",
    "portals_used": ["posterior", "anterior", "lateral"]
  }},
  "safety": {{
    "axillary_nerve_risk": "no inferior capsule work performed",
    "suprascapular_nerve_risk": "no work near spinoglenoid notch",
    "anchor_placement": "all anchors flush, no intra-articular penetration",
    "acromioplasty": "adequate flat undersurface without excessive resection",
    "iatrogenic_injury": "none observed"
  }},
  "perioperative": {{
    "procedure_time_estimate": "75 minutes",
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

RECONCILIATION_PROMPT = """You are the final verification step for shoulder arthroscopy procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Rotator cuff tear: Is there actually a tear? Confirm partial vs full-thickness, Ellman/Cofield grade, which tendon, retraction stage
- Labral tear: Confirm clock-face position, SLAP type or Bankart type, tissue quality
- Cartilage: Confirm Outerbridge grade on glenoid and humeral head — distinguish bare area (normal) from true cartilage loss
- Biceps: Confirm condition of long head, anchor stability, pulley integrity
- Impingement: Confirm subacromial vs internal type

**Intervention verification:**
- Rotator cuff repair: Did repair construct actually complete? Count anchors, confirm row configuration, suture passage, knot/knotless fixation
- Labral repair: Count anchors, verify clock-face positions, confirm labral reduction
- Decompression: Confirm adequate bone removal (acromioplasty) or tissue resection (bursectomy)
- Biceps tenotomy/tenodesis: Confirm tendon was actually cut/secured
- Did the intervention actually complete? (anchor placed vs full repair construct)
- Was the correct technique used?

**Negative findings verification:**
- For structures claimed as normal, do they indeed appear normal?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a finding is real but details are slightly off (e.g., Ellman II vs III), INCLUDE it with corrected details
- Only REJECT if the finding genuinely does not exist

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE (Shoulder Arthroscopy CPT):**
- 29806: Arthroscopy, shoulder, surgical; capsulorrhaphy
- 29807: Arthroscopy, shoulder, surgical; repair of SLAP lesion
- 29819: Arthroscopy, shoulder, surgical; removal of loose body
- 29820: Arthroscopy, shoulder, diagnostic; synovectomy, partial
- 29821: Arthroscopy, shoulder, diagnostic; synovectomy, complete
- 29822: Arthroscopy, shoulder, surgical; debridement, limited
- 29823: Arthroscopy, shoulder, surgical; debridement, extensive
- 29824: Arthroscopy, shoulder, surgical; distal clavicle excision (Mumford)
- 29826: Arthroscopy, shoulder, surgical; subacromial decompression
- 29827: Arthroscopy, shoulder, surgical; rotator cuff repair
- 29828: Arthroscopy, shoulder, surgical; biceps tenodesis
- ICD-10: M75.1x (rotator cuff tear/rupture), S43.4x (sprain of shoulder joint — labral tear), M75.4x (impingement syndrome), M19.01x (primary osteoarthritis, shoulder)

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "supraspinatus",
      "classification": "full_thickness_tear",
      "location": "anterior_supraspinatus_footprint",
      "ellman_grade": null,
      "cofield_size": "medium",
      "patte_stage": 1,
      "outerbridge_grade": null,
      "clock_face_position": null,
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "rotator_cuff_repair",
      "details": "Double-row suture bridge repair with 2 medial + 2 lateral knotless anchors",
      "anchor_count": 4,
      "repair_configuration": "suture_bridge",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Subscapularis intact — normal footprint and comma sign",
    "Anterior labrum 3-6 o'clock — no Bankart lesion",
    "Biceps anchor stable — no SLAP lesion",
    "Glenoid cartilage Outerbridge 0"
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
    "cpt_codes": [{{"code": "29827", "description": "Arthroscopy, shoulder, surgical; rotator cuff repair", "justification": "Complete double-row suture bridge repair of supraspinatus confirmed"}}],
    "icd10_codes": [{{"code": "M75.110", "description": "Incomplete rotator cuff tear or rupture of right shoulder", "justification": "Full-thickness supraspinatus tear confirmed on arthroscopic examination"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt — Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a shoulder arthroscopy.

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
- Include: positioning/setup, portals used, diagnostic arthroscopy findings, negative findings, interventions performed, repair construct details, outcome
- Be specific about techniques (e.g., "double-row suture bridge rotator cuff repair" not just "cuff repair")
- Explicitly state negative findings (e.g., "subscapularis was intact with normal footprint insertion")
- Include standard of care confirmation (all structures examined, diagnostic before intervention)
- Include procedure time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. All glenohumeral and subacromial structures were systematically inspected
2. Diagnostic arthroscopy was completed before intervention
3. All identified pathology was addressed (or note why not)

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.
This is a documentation requirement — absence of mention is NOT the same as normal.

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Right shoulder arthroscopy was performed with the patient in the beach chair position with the arm in a spider limb positioner. Posterior, anterior, and lateral portals were established. Diagnostic glenohumeral arthroscopy revealed a full-thickness tear of the supraspinatus measuring approximately 2cm (Cofield medium, Patte Stage 1 retraction). The subscapularis was intact with a normal comma sign. The biceps long head showed moderate fraying and was treated with tenotomy. The anterior labrum was intact from 3 to 6 o'clock with no Bankart lesion. The superior labrum showed Type I fraying without detachment. Glenoid and humeral head cartilage were Outerbridge grade 0. In the subacromial space, the rotator cuff was repaired using a double-row suture bridge technique with 2 medial loaded anchors and 2 lateral knotless anchors achieving complete footprint coverage. Subacromial decompression with anterior acromioplasty was also performed. Estimated procedure time was 90 minutes with minimal blood loss."

**BAD EXAMPLE:**
"Shoulder scope. Cuff tear fixed. Decompression done."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a shoulder arthroscopy into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, structures visible, positioning, portals
- Deep (60s windows): Detailed pathology classification, negative findings, diagnostic vs intervention
- Short (5min windows): Aggregated trends, completeness tracking, cumulative negative findings
- Long (15min windows): Comprehensive summaries with findings, interventions, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Explicitly list ALL negative findings (structures examined and found normal)
- Include glenohumeral and subacromial completeness tracking
- Include standard of care, positioning, portals, perioperative data
- Include billing codes from Long tier data
- Document any contradictions you resolved and how
- For rotator cuff tears: consolidate Ellman/Cofield/Patte classifications
- For labral tears: consolidate clock-face positions and SLAP/Bankart typing
- For repairs: consolidate anchor counts, row configuration, and construct details

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "supraspinatus",
      "description": "Full-thickness tear of supraspinatus, 2cm, Patte Stage 1",
      "classification": "full_thickness_tear",
      "location": "anterior_supraspinatus_footprint",
      "ellman_grade": null,
      "cofield_size": "medium",
      "patte_stage": 1,
      "outerbridge_grade": null,
      "clock_face_position": null,
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "rotator_cuff_repair_double_row",
      "details": "Double-row suture bridge repair with 2 medial + 2 lateral knotless anchors",
      "instruments_used": ["suture_anchor", "suture_passer", "knot_pusher"],
      "anchor_count": 4,
      "repair_configuration": "suture_bridge",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "Subscapularis intact with normal footprint and comma sign",
    "Anterior labrum 3-6 o'clock — no Bankart lesion",
    "Biceps anchor stable — no SLAP lesion"
  ],
  "glenohumeral_completeness": {{
    "superior_labrum_biceps_anchor": true,
    "anterior_labrum_capsule": true,
    "posterior_labrum": true,
    "posterosuperior_labrum": true,
    "subscapularis": true,
    "supraspinatus_articular": true,
    "infraspinatus_teres_minor": true,
    "biceps_tendon": true,
    "glenoid_cartilage": true,
    "humeral_head_cartilage": true,
    "axillary_pouch": true,
    "ligaments_sghl_mghl_ighl": true
  }},
  "subacromial_completeness": {{
    "bursal_cuff_surface": true,
    "subacromial_bursa": true,
    "coracoacromial_ligament": true,
    "acromion_undersurface": true,
    "ac_joint": false
  }},
  "standard_of_care": {{
    "all_structures_inspected": true,
    "all_structures_inspected_justification": "string",
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string"
  }},
  "positioning": {{
    "patient_position": "beach_chair",
    "arm_setup": "spider_limb_positioner",
    "portals_used": ["posterior", "anterior", "lateral"]
  }},
  "perioperative": {{
    "procedure_time_estimate": "75 minutes",
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "instruments_detected": ["arthroscope", "probe", "shaver", "burr", "suture_passer", "suture_anchor"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "29827", "description": "Arthroscopy, shoulder, surgical; rotator cuff repair", "justification": "string"}}],
    "icd10_codes": [{{"code": "M75.110", "description": "Incomplete rotator cuff tear or rupture of right shoulder", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported partial tear, Long_1 reported full-thickness tear", "resolution": "Classified as full-thickness per Long tier (more context, bursal-side view confirmed)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated shoulder arthroscopy report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. Either VERIFY (the finding exists) or REJECT (not seen / misidentified)
4. If verified but details need correction (e.g., Ellman II not III, Cofield medium not large), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For repairs: count anchors, verify row configuration, confirm suture passage and fixation
4. For decompression: confirm bone removal or tissue resection
5. For tenotomy/tenodesis: confirm tendon was actually cut/secured
6. Verify or reject — remember: instrument visibility is NOT intervention completion

**NEGATIVE FINDINGS VERIFICATION:**
- For each claimed negative finding, confirm the structure was actually examined
- Remove any that weren't actually visualized in the video

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**PATHOLOGY VERIFICATION CRITERIA:**
- Rotator cuff: Distinguish partial (Ellman) vs full-thickness (Cofield), confirm tendon, assess retraction (Patte)
- Labrum: Confirm clock-face position, SLAP type or Bankart type; distinguish sublabral recess from SLAP II
- Cartilage: Confirm Outerbridge grade; distinguish bare area (normal) from true cartilage loss
- Biceps: Confirm tendon condition, anchor stability
- Impingement: Confirm subacromial vs internal type

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "supraspinatus",
      "description": "Full-thickness tear confirmed",
      "classification": "full_thickness_tear",
      "location": "anterior_supraspinatus_footprint",
      "ellman_grade": null,
      "cofield_size": "medium",
      "patte_stage": 1,
      "outerbridge_grade": null,
      "clock_face_position": null,
      "timestamp": "MM:SS",
      "verification_note": "Clear full-thickness disruption with exposed footprint at reported timestamp"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "rotator_cuff_repair_double_row",
      "details": "Double-row suture bridge confirmed — 2 medial + 2 lateral anchors",
      "instruments_used": ["suture_anchor", "suture_passer"],
      "anchor_count": 4,
      "repair_configuration": "suture_bridge",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Complete repair construct observed with suture bridge configuration"
    }}
  ],
  "verified_negative_findings": [
    "Subscapularis intact — confirmed normal footprint at 04:30",
    "Anterior labrum 3-6 o'clock — no Bankart lesion confirmed"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "biceps",
      "description": "Moderate fraying of biceps long head",
      "classification": "partial_tear",
      "location": "bicipital_groove_exit",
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
  "glenohumeral_completeness": {{
    "superior_labrum_biceps_anchor": {{"inspected": true, "confidence": "high"}},
    "anterior_labrum_capsule": {{"inspected": true, "confidence": "high"}},
    "posterior_labrum": {{"inspected": true, "confidence": "medium"}},
    "posterosuperior_labrum": {{"inspected": true, "confidence": "medium"}},
    "subscapularis": {{"inspected": true, "confidence": "high"}},
    "supraspinatus_articular": {{"inspected": true, "confidence": "high"}},
    "infraspinatus_teres_minor": {{"inspected": true, "confidence": "medium"}},
    "biceps_tendon": {{"inspected": true, "confidence": "high"}},
    "glenoid_cartilage": {{"inspected": true, "confidence": "high"}},
    "humeral_head_cartilage": {{"inspected": true, "confidence": "high"}},
    "axillary_pouch": {{"inspected": true, "confidence": "medium"}},
    "ligaments_sghl_mghl_ighl": {{"inspected": true, "confidence": "medium"}}
  }},
  "subacromial_completeness": {{
    "bursal_cuff_surface": {{"inspected": true, "confidence": "high"}},
    "subacromial_bursa": {{"inspected": true, "confidence": "high"}},
    "coracoacromial_ligament": {{"inspected": true, "confidence": "medium"}},
    "acromion_undersurface": {{"inspected": true, "confidence": "high"}},
    "ac_joint": {{"inspected": false, "confidence": "low"}}
  }},
  "standard_of_care": {{
    "all_structures_inspected": true,
    "all_structures_inspected_justification": "string",
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string"
  }},
  "positioning": {{
    "patient_position": "beach_chair",
    "arm_setup": "spider_limb_positioner",
    "portals_used": ["posterior", "anterior", "lateral"]
  }},
  "perioperative": {{
    "procedure_time_estimate": "75 minutes",
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "29827", "description": "Arthroscopy, shoulder, surgical; rotator cuff repair", "justification": "Complete double-row suture bridge repair of supraspinatus confirmed"}}],
    "icd10_codes": [{{"code": "M75.110", "description": "Incomplete rotator cuff tear or rupture of right shoulder", "justification": "Full-thickness supraspinatus tear confirmed"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a shoulder arthroscopy based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, portals used, diagnostic arthroscopy findings, negative findings, interventions performed, repair construct details, outcome
- Be specific about techniques (e.g., "double-row suture bridge rotator cuff repair" not just "cuff repair")
- Explicitly state negative findings (e.g., "subscapularis was intact with normal footprint insertion")
- Include standard of care confirmation (all structures examined, diagnostic before intervention)
- Include procedure time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. All glenohumeral and subacromial structures were systematically inspected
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
# JSON Schema Instructions — Shoulder-specific structured output
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (examination, repair, decompression, etc.)
  "anatomical_location": string,      // Operative space: glenohumeral, subacromial, ac_joint
  "structures_visualized": [string],  // Structures seen (supraspinatus, labrum, biceps, glenoid, etc.)
  "portal_in_use": string,            // Current portal: posterior, anterior, lateral, anterolateral, or null
  "positioning_setup": string,        // Patient positioning if visible (beach_chair, lateral_decubitus) or null
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string]            // ONLY clinical concerns — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Operative space: glenohumeral, subacromial, ac_joint
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER video quality
  "brief_event": string,              // 3-5 word summary for timeline
  "pathology_detail": {               // Include only if pathology observed
    "rotator_cuff": {
      "tendon": string,               // supraspinatus, infraspinatus, subscapularis, teres_minor
      "tear_type": string,            // partial_articular, partial_bursal, partial_intrasubstance, full_thickness
      "ellman_grade": string,         // I, II, III (partial tears only)
      "cofield_size": string,         // small, medium, large, massive (full-thickness only)
      "patte_stage": integer,         // 1, 2, 3 (retraction)
      "notes": string
    },
    "labrum": {
      "clock_face_position": string,  // e.g., "3-6 o'clock", "11-1 o'clock"
      "tear_type": string,            // bankart_soft_tissue, bony_bankart, slap_I, slap_II, slap_III, slap_IV, posterior_labral
      "bone_loss": string,            // percentage or description if bony Bankart
      "notes": string
    },
    "biceps": {
      "condition": string,            // intact, fraying, partial_tear, complete_rupture, subluxation, dislocation
      "anchor_stability": string,     // stable, detached_slap
      "pulley_integrity": string,     // intact, torn
      "notes": string
    },
    "cartilage": {
      "outerbridge_grade": string,    // 0, I, II, III, IV
      "surface": string,              // glenoid, humeral_head, both
      "size_description": string,     // e.g., "10mm x 8mm"
      "notes": string
    },
    "impingement": string,            // subacromial, internal_posterosuperior, none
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
  "anatomical_location": string,           // Operative spaces covered
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER video quality
  "glenohumeral_structures_examined": [string],  // Structures examined so far
  "subacromial_structures_examined": [string],   // Subacromial structures examined
  "cumulative_negative_findings": [string] // Running list of structures confirmed normal
}"""

LONG_TERM_JSON_SCHEMA = """Given the analyses from this segment, produce ONLY valid JSON with:
{
  "segment_analysis": string,         // Comprehensive summary; <= 300 words
  "primary_activity": string,         // Couple sentences summarizing key activities
  "anatomical_location": string,      // Operative spaces covered
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                     // F1, F2, etc.
    "structure": string,              // supraspinatus, labrum, biceps, cartilage, etc.
    "description": string,            // Detailed finding description
    "classification": string,         // Tear type, Outerbridge grade, SLAP type, Bankart type, etc.
    "location": string,               // Specific anatomical location or clock-face position
    "ellman_grade": string,           // For partial cuff tears
    "cofield_size": string,           // For full-thickness cuff tears
    "patte_stage": integer,           // Retraction stage
    "outerbridge_grade": string,      // For cartilage
    "clock_face_position": string,    // For labral tears
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc.
    "technique": string,              // rotator_cuff_repair, labral_repair, decompression, tenotomy, tenodesis, etc.
    "details": string,                // Technique specifics (single row, double row, suture bridge, anchor type)
    "instruments_used": [string],
    "anchor_count": integer,          // Number of anchors placed
    "repair_configuration": string,   // single_row, double_row, suture_bridge, knotless
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "negative_findings": [string],      // Structures examined and found normal
  "glenohumeral_completeness": {
    "superior_labrum_biceps_anchor": boolean,
    "anterior_labrum_capsule": boolean,
    "posterior_labrum": boolean,
    "posterosuperior_labrum": boolean,
    "subscapularis": boolean,
    "supraspinatus_articular": boolean,
    "infraspinatus_teres_minor": boolean,
    "biceps_tendon": boolean,
    "glenoid_cartilage": boolean,
    "humeral_head_cartilage": boolean,
    "axillary_pouch": boolean,
    "ligaments_sghl_mghl_ighl": boolean
  },
  "subacromial_completeness": {
    "bursal_cuff_surface": boolean,
    "subacromial_bursa": boolean,
    "coracoacromial_ligament": boolean,
    "acromion_undersurface": boolean,
    "ac_joint": boolean
  },
  "standard_of_care": {
    "all_structures_inspected": boolean,
    "all_structures_inspected_justification": string,
    "diagnostic_before_intervention": boolean,
    "diagnostic_before_intervention_justification": string,
    "all_pathology_addressed": boolean,
    "all_pathology_addressed_justification": string
  },
  "positioning": string,              // Patient positioning description
  "portals_used": [string],           // Portals established
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Procedure Summary Schema (for Gemini structured output) — Shoulder-specific
# ============================================================================

PROCEDURE_SUMMARY_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "procedure_type": {"type": "STRING", "description": "Type of procedure (e.g., shoulder arthroscopy, rotator cuff repair, labral repair)"},
        "joint_and_region": {"type": "STRING", "description": "Joint and region (e.g., right shoulder, left shoulder)"},
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "operative_space": {"type": "STRING", "description": "glenohumeral, subacromial, ac_joint"},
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
                    "structure": {"type": "STRING", "description": "Anatomical structure (supraspinatus, labrum, biceps, cartilage, etc.)"},
                    "description": {"type": "STRING", "description": "Detailed finding description"},
                    "location": {"type": "STRING", "description": "Specific anatomical location or clock-face position"},
                    "classification": {
                        "type": "OBJECT",
                        "description": "Pathology classification details",
                        "properties": {
                            "type": {"type": "STRING", "description": "e.g., full_thickness_tear, partial_articular, bankart, slap_II"},
                            "ellman_grade": {"type": "STRING", "description": "I, II, III for partial cuff tears"},
                            "cofield_size": {"type": "STRING", "description": "small, medium, large, massive for full-thickness tears"},
                            "patte_stage": {"type": "INTEGER", "description": "1, 2, 3 for retraction"},
                            "goutallier_grade": {"type": "INTEGER", "description": "0-4 fatty infiltration if MRI context"},
                            "outerbridge_grade": {"type": "STRING", "description": "0, I, II, III, IV for cartilage"},
                            "slap_type": {"type": "STRING", "description": "I, II, III, IV for SLAP lesions"},
                            "bankart_type": {"type": "STRING", "description": "soft_tissue, bony"},
                            "clock_face_position": {"type": "STRING", "description": "e.g., 3-6 o'clock"},
                            "chronicity": {"type": "STRING", "description": "acute, subacute, chronic"},
                        },
                    },
                    "size": {"type": "STRING", "description": "Size description (e.g., 2cm, 15mm x 10mm)"},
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
                    "anchor_count": {"type": "INTEGER"},
                    "repair_configuration": {"type": "STRING", "description": "single_row, double_row, suture_bridge, knotless"},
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
                "all_structures_inspected": {"type": "BOOLEAN"},
                "all_structures_inspected_justification": {"type": "STRING"},
                "diagnostic_before_intervention": {"type": "BOOLEAN"},
                "diagnostic_before_intervention_justification": {"type": "STRING"},
                "all_pathology_addressed": {"type": "BOOLEAN"},
                "all_pathology_addressed_justification": {"type": "STRING"},
            },
        },
        "glenohumeral_completeness": {
            "type": "OBJECT",
            "description": "Which glenohumeral structures were inspected",
            "properties": {
                "superior_labrum_biceps_anchor": {"type": "BOOLEAN"},
                "anterior_labrum_capsule": {"type": "BOOLEAN"},
                "posterior_labrum": {"type": "BOOLEAN"},
                "posterosuperior_labrum": {"type": "BOOLEAN"},
                "subscapularis": {"type": "BOOLEAN"},
                "supraspinatus_articular": {"type": "BOOLEAN"},
                "infraspinatus_teres_minor": {"type": "BOOLEAN"},
                "biceps_tendon": {"type": "BOOLEAN"},
                "glenoid_cartilage": {"type": "BOOLEAN"},
                "humeral_head_cartilage": {"type": "BOOLEAN"},
                "axillary_pouch": {"type": "BOOLEAN"},
                "ligaments_sghl_mghl_ighl": {"type": "BOOLEAN"},
            },
        },
        "subacromial_completeness": {
            "type": "OBJECT",
            "description": "Which subacromial structures were inspected",
            "properties": {
                "bursal_cuff_surface": {"type": "BOOLEAN"},
                "subacromial_bursa": {"type": "BOOLEAN"},
                "coracoacromial_ligament": {"type": "BOOLEAN"},
                "acromion_undersurface": {"type": "BOOLEAN"},
                "ac_joint": {"type": "BOOLEAN"},
            },
        },
        "positioning": {
            "type": "OBJECT",
            "description": "Patient positioning and setup",
            "properties": {
                "patient_position": {"type": "STRING"},
                "arm_setup": {"type": "STRING"},
                "portals_used": {"type": "ARRAY", "items": {"type": "STRING"}},
            },
        },
        "perioperative": {
            "type": "OBJECT",
            "description": "Perioperative data estimates",
            "properties": {
                "procedure_time": {"type": "STRING"},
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
