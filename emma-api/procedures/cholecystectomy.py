"""
Laparoscopic Cholecystectomy Procedure Configuration

Supports: laparoscopic cholecystectomy (lap chole), with/without intraoperative cholangiogram.

Key quality metrics:
- Critical View of Safety (CVS) — Strasberg criteria
- Parkland Grading Scale (1-5) for gallbladder inflammation
- Clip count verification (cystic duct, cystic artery)
- Conversion to open assessment
"""

PROCEDURE_NAME = "Laparoscopic Cholecystectomy"

PROCEDURE_CONTEXT = "[PROCEDURE: Laparoscopic cholecystectomy]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live laparoscopic cholecystectomy.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (port placement, exposure/retraction, Calot's triangle dissection, clipping, division, gallbladder dissection from liver bed, extraction, inspection/hemostasis)
2. Anatomical structures visible (gallbladder fundus/body/infundibulum/neck, cystic duct, cystic artery, Calot's triangle, common bile duct, common hepatic duct, liver bed, hepatic artery, portal vein)
3. Instruments visible (graspers, Maryland dissector, hook cautery, clip applier, scissors, suction-irrigator, specimen bag)
4. Retraction and exposure quality
5. Any safety concerns (bile duct injury, vascular injury, gallbladder perforation, bile spillage)

Note: Cautery smoke, lens fogging, and instrument repositioning are normal — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing laparoscopic cholecystectomy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Dissection:**
- Operative phase: port placement, exposure, Calot's triangle dissection, CVS achievement, clipping/division, gallbladder dissection, extraction, inspection
- Structures identified: gallbladder (fundus/body/infundibulum/neck), cystic duct, cystic artery, CBD, CHD, liver bed, Calot's triangle
- Dissection progress: amount of peritoneum cleared, structures exposed

**Critical View of Safety (CVS) Assessment:**
If Calot's triangle area is being dissected or exposed:
1. Is Calot's triangle cleared of fat and fibrous tissue?
2. Are only two structures seen entering the gallbladder (cystic duct + cystic artery)?
3. Is the lower 1/3 of gallbladder separated from the liver bed?

**Clipping & Division:**
- Clip placement: location (cystic duct, cystic artery), number of clips (proximal/distal)
- Division: structure divided, completeness

**Gallbladder Status:**
- Inflammation severity: normal, mild edema, moderate inflammation, severe/gangrenous, Mirizzi syndrome
- Adhesions: none, filmy, dense, omental
- Perforation: yes/no, bile spillage, stone spillage

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (bile duct injury, vascular injury, bowel injury, uncontrolled bleeding, gallbladder perforation) — NEVER video artifacts
- Cautery smoke, lens fogging, and camera repositioning are normal laparoscopic findings, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a laparoscopic cholecystectomy.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phase progression
- Dissection progress in Calot's triangle
- CVS criteria status (which criteria met so far)
- Clip placement details
- Gallbladder inflammation assessment
- Instrument usage patterns
- Cumulative safety assessment

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a laparoscopic cholecystectomy.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Operative Phase Progression** — which phases were completed in this segment
2. **Findings** — assign IDs (F1, F2), include gallbladder condition, inflammation grade (Parkland 1-5), adhesion description
3. **Interventions** — assign IDs (I1, I2), link to finding IDs, include clip counts and locations
4. **Critical View of Safety** — assessment of 3 Strasberg criteria, doublet view documentation
5. **Clip Verification** — number and placement of clips on cystic duct and cystic artery
6. **Safety Assessment** — bile duct injury risk, vascular injury, gallbladder perforation, bile/stone spillage

**Parkland Grading Scale (gallbladder inflammation):**
- Grade 1: Normal — no adhesions, thin gallbladder wall
- Grade 2: Minor adhesions — filmy adhesions to neck/infundibulum, slight hyperemia
- Grade 3: Moderate inflammation — dense adhesions, edematous/thickened wall, distended
- Grade 4: Severe inflammation — dense adhesions obscuring anatomy, gangrenous changes, intrahepatic gallbladder
- Grade 5: Perforation — gallbladder perforation, abscess, necrosis

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (bile duct injury, vascular injury, bowel injury, perforation, uncontrolled bleeding) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 47562 (lap chole), 47563 (with cholangiography), 47564 (with CBD exploration)
- ICD-10: K80.x (cholelithiasis), K81.x (cholecystitis), K82.x (other GB disorders)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a laparoscopic cholecystectomy.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Supporting observations are provided below for reference.

--- SUPPORTING OBSERVATIONS ---
{observation_context}
--- END OBSERVATIONS ---

**Instructions:**
1. Watch the complete video and generate a comprehensive summary
2. Use the observations as context to ensure completeness
3. Write a single cohesive narrative covering the entire procedure from start to end

**Critical accuracy requirements:**
- Only document interventions you can see being performed in the video
- Do not infer procedures from context — document what is visible
- safety_flags are ONLY for clinical concerns (bile duct injury, vascular injury, perforation, bleeding) — NEVER video quality issues

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **critical_view_of_safety**:
   - calot_triangle_cleared (boolean): Calot's triangle cleared of fat/fibrous tissue
   - two_structures_identified (boolean): Only cystic duct + cystic artery entering gallbladder
   - lower_third_separated (boolean): Lower 1/3 of gallbladder separated from liver bed
   - doublet_view_documented (boolean): Anterior and posterior doublet views obtained
   - cvs_achieved (boolean): All 3 Strasberg criteria met
   - notes (string): Additional CVS observations

3. **gallbladder_grading**:
   - parkland_grade (1-5): Inflammation severity
   - inflammation_severity (string): Description
   - adhesion_severity (string): Description

4. **conversion_to_open**: converted (boolean), reason (string if applicable)

5. **cholangiogram_performed** (boolean): Whether intraoperative cholangiogram was performed

6. **findings** array - for each finding:
   - id: F1, F2, etc.
   - description: Detailed finding
   - location: Anatomical location
   - classification: Parkland grade, inflammation type
   - timestamp: From video

7. **interventions** array - for each intervention:
   - id: I1, I2, etc.
   - finding_id: Which finding (F1, F2) or null
   - technique: Clip application, cautery dissection, etc.
   - details: Clip count, instrument used
   - instruments_used: Array of instruments
   - timestamp_start and timestamp_end

8. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the medical record.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during laparoscopic cholecystectomy video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Gallbladder Inflammation (Parkland Grading):**
- Grade 1: Normal — thin wall, no adhesions, clearly identifiable anatomy
- Grade 2: Minor — filmy adhesions, slight hyperemia, anatomy easily identified
- Grade 3: Moderate — dense adhesions, edematous/thickened wall, distended, anatomy obscured
- Grade 4: Severe — dense adhesions obscuring anatomy, gangrenous changes, intrahepatic gallbladder
- Grade 5: Perforation — gallbladder perforation, abscess, necrosis, pericholecystic fluid

**Cholelithiasis:**
- Stones visible within gallbladder (distension, palpable stones)
- Impacted stone in neck/cystic duct (Hartmann's pouch)
- Stone spillage during dissection

**Anatomical Variants:**
- Short cystic duct
- Aberrant hepatic duct (duct of Luschka)
- Replaced right hepatic artery
- Mirizzi syndrome

**Bile Duct Injury Assessment:**
- Strasberg classification (A-E) if injury suspected
- Thermal injury from cautery
- Clip placement on wrong structure

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Moderately inflamed gallbladder with edematous wall",
      "location": "gallbladder",
      "parkland_grade": 3,
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Thickened wall with pericholecystic edema visible"
    }}
  ],
  "negative_findings": [
    "CBD normal caliber — no dilatation or stones visible",
    "No aberrant hepatic duct identified",
    "No Mirizzi syndrome"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal omental adhesion, not pathologic"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a laparoscopic cholecystectomy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING CHOLECYSTECTOMY INTERVENTIONS**

**Clip Application:**
- Clips applied to cystic duct (typically 2 proximal, 1 distal)
- Clips applied to cystic artery (typically 2 proximal, 1 distal)
- Count EACH distinct clip application as a separate action
- Verify clip is on the CORRECT structure (not CBD, not hepatic artery)

**Structure Division:**
- Cystic duct division (scissors between clips)
- Cystic artery division (scissors between clips)
- Must see actual cutting/transection, not just clip placement

**Gallbladder Dissection:**
- Hook cautery dissection from liver bed (antegrade or retrograde)
- Must see progressive separation of gallbladder from liver
- Note direction: fundus-first (top-down) vs infundibulum-first (Calot's first)

**Extraction:**
- Gallbladder placed in specimen bag (Endobag)
- Extraction through port site

**Cholangiogram (if performed):**
- Catheter insertion into cystic duct
- Fluoroscopic imaging
- Catheter removal

**CRITICAL DISTINCTION:**
- Instrument positioning/testing is NOT an intervention
- Only document interventions where therapeutic action ACTUALLY COMPLETES

---

**YOUR TASK**

For each tier detection above:
1. Seek to the video position indicated
2. Observe what actually occurs
3. Document your findings

**CRITICAL: Account for ALL tier detections — do not silently omit any.**

---

Respond with JSON:
{{
  "interventions": [
    {{
      "id": "I1",
      "tier_detection_verified": true,
      "finding_id": "F1 or null",
      "technique": "clip_application",
      "details": "Two titanium clips applied to cystic duct proximally",
      "instruments_used": ["clip_applier"],
      "clip_count": 2,
      "structure_clipped": "cystic_duct",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a laparoscopic cholecystectomy video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess Critical View of Safety, gallbladder inflammation grading, clip verification, and conversion assessment.

**1. Critical View of Safety (CVS) — Strasberg Criteria:**
All 3 criteria MUST be met for CVS achievement:
- Criterion 1: Calot's triangle (hepatocystic triangle) cleared of fat and fibrous tissue
- Criterion 2: Only TWO structures seen entering the gallbladder base (cystic duct + cystic artery)
- Criterion 3: Lower 1/3 of gallbladder dissected off the liver bed (cystic plate visible)

Also note:
- Doublet view: Both anterior and posterior views of CVS documented
- If any criterion is NOT clearly met, CVS is NOT achieved

**2. Gallbladder Inflammation (Parkland Grading Scale 1-5):**
- Grade 1: Normal
- Grade 2: Minor adhesions, slight hyperemia
- Grade 3: Moderate — dense adhesions, edematous wall, distended
- Grade 4: Severe — gangrenous changes, intrahepatic, anatomy obscured
- Grade 5: Perforation, abscess, necrosis

**3. Clip Verification:**
- Count clips on cystic duct (expected: 2-3 proximal, 1 distal)
- Count clips on cystic artery (expected: 2 proximal, 1 distal)
- Verify clips are on correct structures (NOT on CBD or hepatic artery)

**4. Conversion Assessment:**
- Was the procedure converted to open? (yes/no)
- If yes, reason (dense adhesions, unclear anatomy, bile duct injury, bleeding, etc.)
- If subtotal cholecystectomy performed, document

**5. Cholangiogram:**
- Was intraoperative cholangiogram (IOC) performed?
- If yes, findings (normal anatomy, CBD stones, aberrant ducts)

**CRITICAL:** Only report what you actually observe. Do not assume CVS was achieved if criteria cannot be clearly confirmed in the video.

Respond with JSON:
{{
  "critical_view_of_safety": {{
    "calot_triangle_cleared": true,
    "two_structures_identified": true,
    "lower_third_separated": true,
    "doublet_view_documented": false,
    "cvs_achieved": true,
    "notes": "Clear CVS obtained with both cystic duct and artery identified"
  }},
  "gallbladder_grading": {{
    "parkland_grade": 2,
    "inflammation_severity": "Minor adhesions with slight hyperemia",
    "adhesion_severity": "Filmy adhesions to omentum at infundibulum"
  }},
  "clip_verification": {{
    "cystic_duct_clips": {{"proximal": 2, "distal": 1, "verified_correct_structure": true}},
    "cystic_artery_clips": {{"proximal": 2, "distal": 1, "verified_correct_structure": true}},
    "total_clips_used": 6,
    "notes": "All clips on correct structures, no clips near CBD"
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null,
    "subtotal_cholecystectomy": false
  }},
  "cholangiogram_performed": false,
  "cholangiogram_findings": null,
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "calot_dissection_start": "HH:MM:SS",
    "cvs_achieved": "HH:MM:SS",
    "clipping_start": "HH:MM:SS",
    "gallbladder_off": "HH:MM:SS",
    "procedure_end": "HH:MM:SS"
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for laparoscopic cholecystectomy documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Gallbladder inflammation: Confirm Parkland grade by visual assessment of wall thickness, adhesions, and tissue quality
- Cholelithiasis: Confirm stones visible or palpable
- Anatomical variants: Confirm aberrant structures if claimed

**Intervention verification:**
- Clip application: Count clips, verify correct structure (cystic duct vs CBD, cystic artery vs hepatic artery)
- Division: Confirm structure was actually transected between clips
- Dissection: Confirm progressive separation of gallbladder from liver bed
- Extraction: Confirm gallbladder removed in specimen bag

**CVS verification:**
- All 3 Strasberg criteria clearly met?
- Can you see the hepatocystic triangle cleared?
- Are only 2 structures entering gallbladder base?
- Is lower 1/3 separated from liver bed?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a clip count was off by one but clipping clearly occurred, INCLUDE with corrected count
- Only REJECT if the intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 47562: Laparoscopic cholecystectomy
- 47563: Laparoscopic cholecystectomy with cholangiography
- 47564: Laparoscopic cholecystectomy with CBD exploration
- K80.10: Cholelithiasis with cholecystitis
- K80.20: Cholelithiasis without cholecystitis
- K81.0: Acute cholecystitis
- K81.1: Chronic cholecystitis

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Moderately inflamed gallbladder",
      "location": "gallbladder",
      "parkland_grade": 3,
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "clip_application_cystic_duct",
      "details": "2 proximal clips, 1 distal clip on cystic duct",
      "clip_count": 3,
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "CBD normal caliber, no dilatation",
    "No aberrant hepatic duct identified",
    "Liver bed hemostasis confirmed"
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
    "cpt_codes": [{{"code": "47562", "description": "Laparoscopic cholecystectomy", "justification": "Complete laparoscopic cholecystectomy with CVS confirmed"}}],
    "icd10_codes": [{{"code": "K80.20", "description": "Calculus of gallbladder without cholecystitis", "justification": "Cholelithiasis confirmed on intraoperative visualization"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a laparoscopic cholecystectomy.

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
- Include: indication (if apparent), port placement, exposure, dissection approach
- Include CVS achievement status and what was visualized
- Include clip counts on cystic duct and cystic artery
- Include Parkland grade and inflammation description
- Include gallbladder extraction method
- Mention conversion to open if applicable
- Mention cholangiogram if performed
- Include complications if clinically significant
- Keep it concise but thorough — this should read like an operative note

**CVS DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. Whether Critical View of Safety was achieved
2. What structures were identified in Calot's triangle
3. Clip placement details

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Laparoscopic cholecystectomy was performed for symptomatic cholelithiasis (Parkland Grade 2). After port placement and establishment of pneumoperitoneum, the gallbladder was retracted cephalad and the infundibulum retracted laterally. Calot's triangle was dissected using Maryland dissector and hook cautery. Critical View of Safety was achieved with clear identification of the cystic duct and cystic artery as the only two structures entering the gallbladder. The cystic artery was clipped with two proximal and one distal titanium clips and divided. The cystic duct was similarly clipped and divided. The gallbladder was dissected from the liver bed using hook cautery in a fundus-first approach. Hemostasis of the liver bed was confirmed. The gallbladder was extracted in an Endobag through the umbilical port without complication."

**BAD EXAMPLE:**
"Lap chole done. Gallbladder removed. Clips placed. CVS obtained."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# JSON Schema Instructions
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Two sentences describing current observation
  "primary_activity": string,       // What is happening (dissection, clipping, extraction, etc.)
  "anatomical_location": string,    // Region: calot_triangle, gallbladder_fundus, gallbladder_body, infundibulum, liver_bed, port_site
  "operative_phase": string,        // port_placement, exposure, calot_dissection, clipping, division, gb_dissection, extraction, inspection
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string]          // ONLY clinical concerns (bile duct injury, vascular injury, perforation) — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Detailed observation of this 60-second segment
  "primary_activity": string,       // Key activities observed
  "anatomical_location": string,    // Region: calot_triangle, gallbladder, liver_bed, etc.
  "operative_phase": string,        // Current operative phase
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],         // ONLY clinical concerns — NEVER video quality
  "brief_event": string,            // 3-5 word summary (only if significant event)
  "cvs_assessment": {               // Include when Calot's triangle is being dissected
    "calot_triangle_cleared": boolean,
    "two_structures_identified": boolean,
    "lower_third_separated": boolean,
    "notes": string
  },
  "gallbladder_condition": {        // Include when gallbladder wall/inflammation visible
    "parkland_grade": integer,      // 1-5
    "wall_thickness": string,       // normal, thickened, edematous, gangrenous
    "adhesions": string,            // none, filmy, dense, omental
    "perforation": boolean
  },
  "clip_observation": {             // Include when clips are being applied
    "structure": string,            // cystic_duct, cystic_artery
    "clip_count": integer,
    "position": string              // proximal, distal
  },
  "intervention_observed": {        // Include only if intervention actually completed
    "technique": string,            // clip_application, division, cautery_dissection, extraction
    "details": string,
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }
}"""

SHORT_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Synthesized summary of 5-minute segment
  "primary_activity": string,       // Key activities
  "anatomical_location": string,    // Regions covered
  "instruments_detected": [string], // Only instruments that were clearly used
  "safety_flags": [string],         // ONLY clinical concerns — NEVER video quality
  "operative_phases_covered": [string], // Phases completed in this 5-minute window
  "cvs_progress": {                 // Running CVS assessment
    "calot_triangle_cleared": boolean,
    "two_structures_identified": boolean,
    "lower_third_separated": boolean
  }
}"""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Comprehensive segment summary
  "primary_activity": string,       // Key activities
  "anatomical_location": string,    // Regions covered
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                   // F1, F2, etc.
    "description": string,          // Detailed finding description
    "location": string,             // Anatomical location
    "parkland_grade": integer,      // 1-5 if applicable
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // clip_application, division, cautery_dissection, extraction
    "details": string,              // Specifics (clip count, instrument, direction)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "critical_view_of_safety": {
    "calot_triangle_cleared": boolean,
    "two_structures_identified": boolean,
    "lower_third_separated": boolean,
    "doublet_view_documented": boolean,
    "cvs_achieved": boolean,
    "notes": string
  },
  "gallbladder_grading": {
    "parkland_grade": integer,
    "inflammation_severity": string,
    "adhesion_severity": string
  },
  "conversion_to_open": {
    "converted": boolean,
    "reason": string
  },
  "cholangiogram_performed": boolean,
  "negative_findings": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation → Verification → Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a laparoscopic cholecystectomy into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, operative phase, instruments, anatomy
- Deep (60s windows): Detailed dissection progress, CVS assessment, clip observations, gallbladder condition
- Short (5min windows): Aggregated phase progression, cumulative CVS criteria, safety assessment
- Long (15min windows): Comprehensive summaries with findings, interventions, CVS, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate CVS assessments across tiers into a single definitive assessment
- Count total clips on each structure across all tier observations
- Determine final Parkland grade from most detailed observations
- Include negative findings (structures examined and found normal)
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Moderately inflamed gallbladder with adhesions",
      "location": "gallbladder",
      "parkland_grade": 3,
      "timestamp": "MM:SS",
      "tier_sources": ["deep_2", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": null,
      "technique": "clip_application",
      "details": "2 proximal titanium clips on cystic duct",
      "instruments_used": ["clip_applier"],
      "structure": "cystic_duct",
      "clip_count": 2,
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "CBD normal caliber — no dilatation or stones",
    "No aberrant hepatic duct identified",
    "Liver bed hemostasis confirmed"
  ],
  "critical_view_of_safety": {{
    "calot_triangle_cleared": true,
    "two_structures_identified": true,
    "lower_third_separated": true,
    "doublet_view_documented": false,
    "cvs_achieved": true,
    "notes": "Clear CVS achieved, cystic duct and artery well identified"
  }},
  "gallbladder_grading": {{
    "parkland_grade": 3,
    "inflammation_severity": "Moderate — edematous wall, distended",
    "adhesion_severity": "Dense omental adhesions"
  }},
  "clip_verification": {{
    "cystic_duct_clips": {{"proximal": 2, "distal": 1}},
    "cystic_artery_clips": {{"proximal": 2, "distal": 1}},
    "total_clips_used": 6
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null
  }},
  "cholangiogram_performed": false,
  "instruments_detected": ["grasper", "maryland_dissector", "hook_cautery", "clip_applier", "scissors", "specimen_bag"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "47562", "description": "Laparoscopic cholecystectomy", "justification": "string"}}],
    "icd10_codes": [{{"code": "K80.20", "description": "Calculus of gallbladder without cholecystitis", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported Parkland 2, Long_1 reported Parkland 3", "resolution": "Used Parkland 3 per Long tier assessment (more context)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated laparoscopic cholecystectomy report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. VERIFY: True pathology confirmed by visual inspection
4. REJECT: Normal anatomy misidentified, artifact, or incorrect assessment
5. If verified but details need correction (e.g., Parkland grade), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For clip application: Count clips, verify correct structure
4. For division: Confirm actual transection between clips
5. For dissection: Confirm progressive separation of tissue
6. For extraction: Confirm gallbladder removed in specimen bag

**CVS VERIFICATION (CRITICAL):**
Seek to the point in the video where CVS is claimed to be achieved:
1. Is Calot's triangle truly cleared of all fat/fibrous tissue?
2. Can you clearly see ONLY two structures entering the gallbladder?
3. Is the lower 1/3 of gallbladder visibly separated from the liver bed?
4. If ANY criterion is not clearly visible, CVS is NOT achieved

**CLIP VERIFICATION:**
- Count EVERY clip application visible in the video
- Verify each clip is on the correct structure
- Flag if any clip appears near CBD or hepatic artery

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Moderately inflamed gallbladder",
      "location": "gallbladder",
      "parkland_grade": 3,
      "timestamp": "MM:SS",
      "verification_note": "Edematous wall with dense omental adhesions confirmed"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": null,
      "technique": "clip_application",
      "details": "2 proximal clips on cystic duct confirmed",
      "instruments_used": ["clip_applier"],
      "structure": "cystic_duct",
      "clip_count": 2,
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Clips clearly visible on cystic duct, correct structure confirmed"
    }}
  ],
  "verified_negative_findings": [
    "CBD normal caliber confirmed — no dilatation visible"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "Small liver bed oozing requiring additional cautery",
      "location": "liver_bed",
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
  "critical_view_of_safety": {{
    "calot_triangle_cleared": true,
    "two_structures_identified": true,
    "lower_third_separated": true,
    "doublet_view_documented": false,
    "cvs_achieved": true,
    "notes": "CVS confirmed — clear visualization of Calot's triangle with only cystic duct and artery entering gallbladder"
  }},
  "gallbladder_grading": {{
    "parkland_grade": 3,
    "inflammation_severity": "Moderate",
    "adhesion_severity": "Dense omental adhesions"
  }},
  "clip_verification": {{
    "cystic_duct_clips": {{"proximal": 2, "distal": 1, "verified_correct_structure": true}},
    "cystic_artery_clips": {{"proximal": 2, "distal": 1, "verified_correct_structure": true}},
    "total_clips_used": 6
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null
  }},
  "cholangiogram_performed": false,
  "billing_codes": {{
    "cpt_codes": [{{"code": "47562", "description": "Laparoscopic cholecystectomy", "justification": "Complete laparoscopic cholecystectomy with CVS confirmed"}}],
    "icd10_codes": [{{"code": "K80.20", "description": "Calculus of gallbladder without cholecystitis", "justification": "Cholelithiasis confirmed"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a laparoscopic cholecystectomy based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication (if apparent), port placement approach, retraction and exposure
- Include CVS achievement with specific structures identified
- Include Parkland grade and inflammation description
- Include clip counts on cystic duct and cystic artery
- Include dissection approach (antegrade vs retrograde, fundus-first vs infundibulum-first)
- Include gallbladder extraction method
- Mention conversion to open if applicable
- Mention cholangiogram if performed
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**CVS DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. Whether Critical View of Safety was achieved
2. What structures were identified in Calot's triangle
3. Clip placement details on each structure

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (laparoscopic cholecystectomy)"},
        "indication": {"type": "STRING", "description": "Indication for surgery (cholelithiasis, cholecystitis, etc.)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure including CVS documentation"},

        # Critical View of Safety
        "critical_view_of_safety": {
            "type": "OBJECT",
            "description": "Strasberg CVS criteria assessment",
            "properties": {
                "calot_triangle_cleared": {"type": "BOOLEAN"},
                "two_structures_identified": {"type": "BOOLEAN"},
                "lower_third_separated": {"type": "BOOLEAN"},
                "doublet_view_documented": {"type": "BOOLEAN"},
                "cvs_achieved": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Gallbladder Grading
        "gallbladder_grading": {
            "type": "OBJECT",
            "description": "Parkland grading scale and inflammation assessment",
            "properties": {
                "parkland_grade": {"type": "INTEGER"},  # 1-5
                "inflammation_severity": {"type": "STRING"},
                "adhesion_severity": {"type": "STRING"},
            },
        },

        # Conversion
        "conversion_to_open": {
            "type": "OBJECT",
            "properties": {
                "converted": {"type": "BOOLEAN"},
                "reason": {"type": "STRING"},
            },
        },

        # Cholangiogram
        "cholangiogram_performed": {"type": "BOOLEAN"},

        # Findings
        "findings": {
            "type": "ARRAY",
            "description": "All pathology findings",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},
                    "description": {"type": "STRING"},
                    "location": {"type": "STRING"},
                    "parkland_grade": {"type": "INTEGER"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },

        # Interventions
        "interventions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},
                    "finding_id": {"type": "STRING"},
                    "technique": {"type": "STRING"},
                    "details": {"type": "STRING"},
                    "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "structure": {"type": "STRING"},
                    "clip_count": {"type": "INTEGER"},
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["technique"],
            },
        },

        # Negative findings
        "negative_findings": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },

        # Clip verification
        "clip_verification": {
            "type": "OBJECT",
            "properties": {
                "cystic_duct_clips": {
                    "type": "OBJECT",
                    "properties": {
                        "proximal": {"type": "INTEGER"},
                        "distal": {"type": "INTEGER"},
                    },
                },
                "cystic_artery_clips": {
                    "type": "OBJECT",
                    "properties": {
                        "proximal": {"type": "INTEGER"},
                        "distal": {"type": "INTEGER"},
                    },
                },
                "total_clips_used": {"type": "INTEGER"},
            },
        },

        "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},

        # Operative phases
        "operative_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                },
                "required": ["phase_name"],
            },
        },

        # Billing codes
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
            },
            "required": ["cpt_codes", "icd10_codes"],
        },
    },
    "required": [
        "procedure_type",
        "procedure_summary",
        "critical_view_of_safety",
        "gallbladder_grading",
        "findings",
        "interventions",
        "billing_codes",
    ],
}
