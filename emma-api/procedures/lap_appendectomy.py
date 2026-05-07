"""
Laparoscopic Appendectomy Procedure Configuration

Supports:
- Standard 3-port laparoscopic appendectomy
- Single-incision laparoscopic appendectomy (SILS)
- Interval appendectomy (post-abscess drainage)
- Complicated appendicitis (perforated, gangrenous, abscess)

Key quality metrics:
- Appendiceal base security (stump integrity)
- Mesoappendix hemostasis (appendiceal artery control)
- Contamination management (spillage, irrigation)
- Specimen retrieval completeness (retained appendicolith check)
"""

PROCEDURE_NAME = "Laparoscopic Appendectomy"

PROCEDURE_CONTEXT = "[PROCEDURE: Laparoscopic appendectomy]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live laparoscopic appendectomy.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (port placement, diagnostic laparoscopy, appendix identification/mobilization, mesoappendix dissection, base ligation, appendix division, specimen retrieval, irrigation, inspection/hemostasis)
2. Anatomical structures visible (appendix — base/body/tip, cecum, terminal ileum, ileocecal junction, mesoappendix, right iliac fossa, peritoneum, right ovary/tube if female)
3. Instruments visible (graspers, Babcock, Maryland dissector, scissors, energy device — Harmonic/LigaSure/monopolar/bipolar, endoloop, stapler, clip applier, endobag, suction-irrigator)
4. Appendix condition if visible (inflammation grade, tip position, adhesions)
5. Any safety concerns (cecal injury, mesoappendix bleeding, stump compromise, ureter proximity, thermal injury to bowel)

Note: Cautery smoke, lens fogging, and instrument repositioning are normal — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing laparoscopic appendectomy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Dissection:**
- Operative phase: port placement, diagnostic laparoscopy, appendix identification, mobilization, mesoappendix dissection, base ligation, division, specimen retrieval, irrigation, inspection/hemostasis
- Structures identified: appendix (base/body/tip), cecum, terminal ileum, ileocecal junction, mesoappendix (appendiceal artery), right iliac fossa, peritoneum
- Appendix tip position: pelvic, retrocecal, preileal, postileal, subcecal
- Dissection progress: mesoappendix division, window creation at base, skeletonization

**Appendix Assessment:**
- Inflammation grade: normal, mildly inflamed, suppurative, gangrenous, perforated
- Adhesions: none, filmy, dense (omental, peritoneal)
- Abscess: present/absent, location, estimated size
- Contamination: contained, localized spillage, free pus, fecal contamination

**Mesoappendix Dissection:**
- Technique: energy device (Harmonic, LigaSure, monopolar, bipolar), clips, stapler
- Appendiceal artery control: identified, divided, hemostasis confirmed
- Bleeding: none, minor oozing, active bleeding requiring intervention

**Base Ligation:**
- Technique: endoloop (number of loops), endoscopic stapler (endo-GIA), clips (Hem-o-lok), suture
- Base condition: normal, inflamed, friable, necrotic
- Stump integrity: secure, concerning

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (cecal injury, stump leak/blowout, mesoappendix bleeding, ureter injury, iliac vessel injury, thermal bowel injury, retained appendicolith) — NEVER video artifacts
- Cautery smoke, lens fogging, and camera repositioning are normal laparoscopic findings, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a laparoscopic appendectomy.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phase progression
- Appendix assessment (inflammation grade, tip position, adhesions, abscess)
- Mesoappendix dissection progress and technique
- Base ligation method and stump assessment
- Contamination status and irrigation if performed
- Instrument usage patterns
- Cumulative safety assessment

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a laparoscopic appendectomy.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Operative Phase Progression** — which phases were completed in this segment
2. **Findings** — assign IDs (F1, F2), include appendix condition, inflammation grade, tip position, adhesion description, abscess if present
3. **Interventions** — assign IDs (I1, I2), link to finding IDs, include technique details (energy device type, loop count, stapler loads)
4. **Mesoappendix Hemostasis** — appendiceal artery control method, completeness
5. **Base Ligation** — technique, number of loops/staple loads/clips, stump condition
6. **Contamination Assessment** — spillage, irrigation performed, cultures taken
7. **Safety Assessment** — cecal injury, stump integrity, bleeding, ureter protection, thermal injury

**Appendix Inflammation Grading:**
- Normal: No inflammation, appendix appears healthy
- Mildly inflamed: Hyperemic, mildly edematous, serosal injection
- Suppurative: Tense, distended, fibrinopurulent exudate, walled-off pus
- Gangrenous: Necrotic wall, green-black discoloration, friable tissue
- Perforated: Visible hole in appendix wall, fecal contamination, free pus

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (cecal injury, stump leak, mesoappendix bleeding, ureter injury, iliac vessel injury, thermal bowel injury, retained appendicolith) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 44970 (laparoscopic appendectomy), 44979 (unlisted laparoscopic procedure)
- ICD-10: K35.2 (acute with generalized peritonitis), K35.3 (acute with localized peritonitis), K35.80 (unspecified acute appendicitis), K36 (other appendicitis), K37 (unspecified appendicitis)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a laparoscopic appendectomy.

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
- safety_flags are ONLY for clinical concerns (cecal injury, stump leak, mesoappendix bleeding, ureter injury, thermal bowel injury) — NEVER video quality issues

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **appendix_assessment**:
   - inflammation_grade (string): normal, mildly_inflamed, suppurative, gangrenous, perforated
   - tip_position (string): pelvic, retrocecal, preileal, postileal, subcecal
   - adhesions (string): none, filmy, dense
   - abscess (object): present (boolean), location (string), size_estimate (string)
   - contamination (string): contained, localized_spillage, free_pus, fecal_contamination

3. **mesoappendix_dissection**:
   - technique (string): energy_device, clips, stapler, combination
   - energy_device_type (string): harmonic, ligasure, monopolar, bipolar (if applicable)
   - appendiceal_artery_controlled (boolean)
   - hemostasis_confirmed (boolean)
   - notes (string)

4. **base_ligation**:
   - technique (string): endoloop, stapler, clips, suture
   - loop_count (integer): number of endoloops applied (if applicable)
   - stapler_loads (integer): number of stapler firings (if applicable)
   - stump_condition (string): secure, concerning, compromised
   - notes (string)

5. **specimen_retrieval**:
   - method (string): endobag, through_trocar
   - appendicolith_check (boolean): whether checked for retained appendicolith
   - specimen_intact (boolean)

6. **conversion_to_open**: converted (boolean), reason (string if applicable)

7. **findings** array - for each finding:
   - id: F1, F2, etc.
   - description: Detailed finding
   - location: Anatomical location
   - classification: Inflammation grade, adhesion type
   - timestamp: From video

8. **interventions** array - for each intervention:
   - id: I1, I2, etc.
   - finding_id: Which finding (F1, F2) or null
   - technique: Energy dissection, endoloop ligation, staple division, etc.
   - details: Instrument used, loop count, stapler loads
   - instruments_used: Array of instruments
   - timestamp_start and timestamp_end

9. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the medical record.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during laparoscopic appendectomy video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Appendix Inflammation:**
- Normal: Healthy-appearing appendix, no inflammation
- Mildly inflamed: Hyperemic serosa, mild edema, serosal injection
- Suppurative: Tense and distended, fibrinopurulent exudate, walled-off pus
- Gangrenous: Necrotic wall, green-black discoloration, friable tissue
- Perforated: Visible defect in appendix wall, extraluminal contamination

**Appendix Tip Position:**
- Pelvic: Tip pointing toward pelvis
- Retrocecal: Tip behind cecum (most common, can be difficult to mobilize)
- Preileal: Tip anterior to terminal ileum
- Postileal: Tip posterior to terminal ileum
- Subcecal: Tip inferior to cecum

**Associated Pathology:**
- Periappendicular abscess (walled-off collection)
- Omental wrapping (omentum adherent to appendix)
- Cecal pole inflammation (inflammation extending to cecal base)
- Free pus in pelvis or right iliac fossa
- Appendicolith (calcified fecalith visible)

**Anatomical Variants / DDx:**
- Meckel's diverticulum (must exclude)
- Ovarian pathology in female patients (torsion, cyst, ectopic)
- Mesenteric lymphadenitis
- Crohn's ileitis (terminal ileum inflammation)

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Gangrenous appendicitis with tip perforation",
      "location": "appendix",
      "inflammation_grade": "gangrenous",
      "tip_position": "retrocecal",
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Necrotic discoloration of appendix wall with visible perforation at tip"
    }}
  ],
  "negative_findings": [
    "Cecum normal — no extension of inflammation to cecal base",
    "Terminal ileum normal — no Crohn's changes",
    "No Meckel's diverticulum identified",
    "Right ovary/tube normal (if female)"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal omental adhesion, not pathologic"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a laparoscopic appendectomy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING APPENDECTOMY INTERVENTIONS**

**Mesoappendix Dissection:**
- Energy device division (Harmonic, LigaSure, monopolar/bipolar cautery)
- Clip application to mesoappendix/appendiceal artery (Hem-o-lok, titanium)
- Stapler division of mesoappendix
- Must see actual tissue division, not just instrument positioning

**Base Ligation:**
- Endoloop application (count each loop — typically 2-3 loops)
- Endoscopic stapler firing across appendiceal base
- Clip application (Hem-o-lok) at base
- Suture ligation of base
- Must witness loop/stapler/clip actually deployed and secured

**Appendix Division:**
- Scissors or energy device division between ligatures/staple lines
- Must see actual transection of appendix

**Specimen Retrieval:**
- Appendix placed in endobag (Endobag)
- Extraction through port site or trocar
- Must see specimen entering retrieval device

**Irrigation:**
- Suction-irrigator used to wash operative field
- Irrigation of right iliac fossa, pelvis, or paracolic gutter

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
      "technique": "endoloop_ligation",
      "details": "Two endoloops applied to appendiceal base proximally, one distally",
      "instruments_used": ["endoloop"],
      "loop_count": 3,
      "structure": "appendiceal_base",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a laparoscopic appendectomy video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess appendix condition, mesoappendix hemostasis, base ligation security, contamination management, and conversion assessment.

**1. Appendix Assessment:**
- Inflammation grade: normal, mildly_inflamed, suppurative, gangrenous, perforated
- Tip position: pelvic, retrocecal, preileal, postileal, subcecal
- Adhesions: none, filmy, dense
- Abscess: present/absent, location, size

**2. Mesoappendix Hemostasis:**
- Technique used (energy device type, clips, stapler)
- Appendiceal artery identified and controlled
- Complete hemostasis confirmed
- Any bleeding requiring additional intervention

**3. Base Ligation Security:**
- Technique: endoloop (count), stapler (loads), clips, suture
- Base tissue quality: normal, inflamed, friable, necrotic
- Stump appearance: secure, oozing, concerning
- Adequate margin from cecum

**4. Contamination Management:**
- Spillage: none, contained, localized, diffuse
- Irrigation performed: yes/no, volume estimate, locations irrigated
- Cultures taken: yes/no
- Drain placed: yes/no

**5. Conversion Assessment:**
- Was the procedure converted to open? (yes/no)
- If yes, reason (dense adhesions, unclear anatomy, bleeding, perforation, retrocecal difficulty, etc.)

**6. Diagnostic Laparoscopy:**
- Other pathology identified (ovarian, Meckel's, Crohn's, lymphadenitis)
- Pelvis inspected
- Run of small bowel performed (if applicable)

**CRITICAL:** Only report what you actually observe. Do not assume findings if they cannot be clearly confirmed in the video.

Respond with JSON:
{{
  "appendix_assessment": {{
    "inflammation_grade": "suppurative",
    "tip_position": "retrocecal",
    "adhesions": "filmy",
    "abscess": {{"present": false, "location": null, "size_estimate": null}},
    "contamination": "contained"
  }},
  "mesoappendix_hemostasis": {{
    "technique": "energy_device",
    "energy_device_type": "harmonic",
    "appendiceal_artery_controlled": true,
    "hemostasis_confirmed": true,
    "additional_intervention_needed": false,
    "notes": "Mesoappendix divided with Harmonic scalpel, appendiceal artery controlled"
  }},
  "base_ligation": {{
    "technique": "endoloop",
    "loop_count": 3,
    "stapler_loads": null,
    "base_tissue_quality": "mildly inflamed but viable",
    "stump_condition": "secure",
    "cecal_margin_adequate": true,
    "notes": "Two proximal and one distal endoloop, stump appears secure"
  }},
  "contamination_management": {{
    "spillage": "none",
    "irrigation_performed": false,
    "irrigation_locations": [],
    "cultures_taken": false,
    "drain_placed": false
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null
  }},
  "diagnostic_laparoscopy": {{
    "other_pathology": [],
    "pelvis_inspected": true,
    "small_bowel_run": false,
    "notes": "No other pathology identified on diagnostic laparoscopy"
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "diagnostic_laparoscopy": "HH:MM:SS",
    "appendix_identified": "HH:MM:SS",
    "mesoappendix_division_start": "HH:MM:SS",
    "base_ligation": "HH:MM:SS",
    "appendix_divided": "HH:MM:SS",
    "specimen_retrieved": "HH:MM:SS",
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

RECONCILIATION_PROMPT = """You are the final verification step for laparoscopic appendectomy documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Appendix inflammation: Confirm grade by visual assessment of wall color, edema, necrosis, perforation
- Abscess: Confirm walled-off collection if claimed
- Contamination: Confirm spillage extent
- Tip position: Confirm anatomical relationship to cecum

**Intervention verification:**
- Mesoappendix dissection: Confirm energy device/clip/stapler use and complete division
- Base ligation: Count endoloops / stapler firings / clips, verify secure application
- Division: Confirm appendix actually transected between ligatures
- Specimen retrieval: Confirm appendix removed in endobag or through trocar
- Irrigation: Confirm suction-irrigator used, areas irrigated

**Safety verification:**
- Cecal integrity: No injury to cecum during dissection
- Stump integrity: Ligatures/staple line secure, no leak
- Hemostasis: No active bleeding from mesoappendix stump
- Ureter: Not visualized near dissection (or confirmed safe)
- Adjacent bowel: No thermal injury

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a loop count was off by one but ligation clearly occurred, INCLUDE with corrected count
- Only REJECT if the intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 44970: Laparoscopic appendectomy
- 44979: Unlisted laparoscopic procedure, appendix
- K35.2: Acute appendicitis with generalized peritonitis
- K35.3: Acute appendicitis with localized peritonitis
- K35.80: Unspecified acute appendicitis
- K36: Other appendicitis
- K37: Unspecified appendicitis

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Gangrenous appendicitis with tip perforation",
      "location": "appendix",
      "inflammation_grade": "gangrenous",
      "tip_position": "retrocecal",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "mesoappendix_dissection",
      "details": "Mesoappendix divided with Harmonic scalpel, appendiceal artery controlled",
      "technique": "energy_device",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Cecum intact — no injury during dissection",
    "Terminal ileum normal — no Crohn's changes",
    "No Meckel's diverticulum identified",
    "Stump hemostasis confirmed"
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
    "cpt_codes": [{{"code": "44970", "description": "Laparoscopic appendectomy", "justification": "Complete laparoscopic appendectomy with secure base ligation confirmed"}}],
    "icd10_codes": [{{"code": "K35.80", "description": "Unspecified acute appendicitis", "justification": "Acutely inflamed appendix confirmed on intraoperative visualization"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a laparoscopic appendectomy.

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
- Include: indication (if apparent), port placement configuration
- Include diagnostic laparoscopy findings
- Include appendix condition (inflammation grade, tip position, adhesions)
- Include mesoappendix dissection technique and hemostasis
- Include base ligation technique with loop/stapler/clip count
- Include specimen retrieval method
- Mention contamination and irrigation if relevant
- Mention conversion to open if applicable
- Include complications if clinically significant
- Keep it concise but thorough — this should read like an operative note

**BASE LIGATION DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. Base ligation technique (endoloop, stapler, clips, suture)
2. Number of ligatures/stapler loads applied
3. Stump condition after ligation

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Laparoscopic appendectomy was performed for acute appendicitis. A standard 3-port technique was employed with a 10/12mm umbilical trocar, 5mm suprapubic trocar, and 5mm left lower quadrant trocar. Diagnostic laparoscopy revealed a suppurative appendix in the pelvic position with filmy adhesions to the pelvic sidewall. The appendix was mobilized and the mesoappendix was divided using the Harmonic scalpel with control of the appendiceal artery. The appendiceal base was ligated with two proximal and one distal endoloops. The appendix was divided between the ligatures and the stump appeared secure. The specimen was retrieved in an Endobag through the umbilical port. The operative field was irrigated and hemostasis was confirmed. No complications were encountered."

**BAD EXAMPLE:**
"Appy done. Appendix removed. Loops placed. Looked fine."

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
  "primary_activity": string,       // What is happening (dissection, ligation, division, etc.)
  "anatomical_location": string,    // Region: appendix_base, appendix_body, appendix_tip, mesoappendix, cecum, terminal_ileum, right_iliac_fossa, pelvis
  "operative_phase": string,        // port_placement, diagnostic_laparoscopy, identification, mobilization, mesoappendix_dissection, base_ligation, division, specimen_retrieval, irrigation, inspection
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string]          // ONLY clinical concerns (cecal injury, stump leak, mesoappendix bleeding, ureter injury, thermal bowel injury) — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Detailed observation of this 60-second segment
  "primary_activity": string,       // Key activities observed
  "anatomical_location": string,    // Region: appendix, mesoappendix, cecum, terminal_ileum, right_iliac_fossa, pelvis
  "operative_phase": string,        // Current operative phase
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],         // ONLY clinical concerns — NEVER video quality
  "brief_event": string,            // 3-5 word summary (only if significant event)
  "appendix_assessment": {          // Include when appendix is visible
    "inflammation_grade": string,   // normal, mildly_inflamed, suppurative, gangrenous, perforated
    "tip_position": string,         // pelvic, retrocecal, preileal, postileal, subcecal
    "adhesions": string,            // none, filmy, dense
    "abscess_present": boolean,
    "contamination": string         // contained, localized_spillage, free_pus, fecal_contamination
  },
  "mesoappendix_observation": {     // Include when mesoappendix is being dissected
    "technique": string,            // energy_device, clips, stapler
    "energy_device_type": string,   // harmonic, ligasure, monopolar, bipolar
    "artery_controlled": boolean,
    "hemostasis": string            // confirmed, oozing, active_bleeding
  },
  "base_ligation_observation": {    // Include when base is being ligated
    "technique": string,            // endoloop, stapler, clips, suture
    "count": integer,               // number of loops/loads/clips applied
    "position": string              // proximal, distal
  },
  "intervention_observed": {        // Include only if intervention actually completed
    "technique": string,            // mesoappendix_dissection, base_ligation, division, specimen_retrieval, irrigation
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
  "appendix_condition": {           // Running appendix assessment
    "inflammation_grade": string,
    "tip_position": string,
    "adhesions": string,
    "contamination": string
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
    "inflammation_grade": string,   // normal, mildly_inflamed, suppurative, gangrenous, perforated
    "tip_position": string,         // pelvic, retrocecal, preileal, postileal, subcecal
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // mesoappendix_dissection, base_ligation, division, specimen_retrieval, irrigation
    "details": string,              // Specifics (energy device type, loop count, stapler loads)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "appendix_assessment": {
    "inflammation_grade": string,
    "tip_position": string,
    "adhesions": string,
    "abscess": {"present": boolean, "location": string, "size_estimate": string},
    "contamination": string
  },
  "mesoappendix_hemostasis": {
    "technique": string,
    "energy_device_type": string,
    "artery_controlled": boolean,
    "hemostasis_confirmed": boolean
  },
  "base_ligation": {
    "technique": string,
    "loop_count": integer,
    "stapler_loads": integer,
    "stump_condition": string
  },
  "specimen_retrieval": {
    "method": string,
    "appendicolith_check": boolean,
    "specimen_intact": boolean
  },
  "conversion_to_open": {
    "converted": boolean,
    "reason": string
  },
  "contamination_management": {
    "spillage": string,
    "irrigation_performed": boolean,
    "drain_placed": boolean
  },
  "negative_findings": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation → Verification → Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a laparoscopic appendectomy into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, operative phase, instruments, anatomy
- Deep (60s windows): Detailed dissection progress, appendix assessment, mesoappendix/base observations
- Short (5min windows): Aggregated phase progression, cumulative condition assessment, safety
- Long (15min windows): Comprehensive summaries with findings, interventions, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate appendix assessments across tiers into a single definitive assessment
- Determine final inflammation grade from most detailed observations
- Count total endoloops/stapler loads/clips across all tier observations
- Include negative findings (structures examined and found normal)
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Suppurative appendicitis in pelvic position with filmy adhesions",
      "location": "appendix",
      "inflammation_grade": "suppurative",
      "tip_position": "pelvic",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_2", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": null,
      "technique": "mesoappendix_dissection",
      "details": "Mesoappendix divided with Harmonic scalpel, appendiceal artery controlled",
      "instruments_used": ["harmonic_scalpel"],
      "energy_device_type": "harmonic",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "Cecum intact — no injury during dissection",
    "Terminal ileum normal — no Crohn's changes",
    "No Meckel's diverticulum identified",
    "Right ovary/tube normal (if female)"
  ],
  "appendix_assessment": {{
    "inflammation_grade": "suppurative",
    "tip_position": "pelvic",
    "adhesions": "filmy",
    "abscess": {{"present": false, "location": null, "size_estimate": null}},
    "contamination": "contained"
  }},
  "mesoappendix_hemostasis": {{
    "technique": "energy_device",
    "energy_device_type": "harmonic",
    "artery_controlled": true,
    "hemostasis_confirmed": true
  }},
  "base_ligation": {{
    "technique": "endoloop",
    "loop_count": 3,
    "stapler_loads": null,
    "stump_condition": "secure",
    "cecal_margin_adequate": true
  }},
  "specimen_retrieval": {{
    "method": "endobag",
    "appendicolith_check": true,
    "specimen_intact": true
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null
  }},
  "contamination_management": {{
    "spillage": "none",
    "irrigation_performed": false,
    "drain_placed": false
  }},
  "instruments_detected": ["grasper", "babcock", "maryland_dissector", "harmonic_scalpel", "endoloop", "scissors", "endobag", "suction_irrigator"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "44970", "description": "Laparoscopic appendectomy", "justification": "string"}}],
    "icd10_codes": [{{"code": "K35.80", "description": "Unspecified acute appendicitis", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported mildly inflamed, Long_1 reported suppurative", "resolution": "Used suppurative per Long tier assessment (more context)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated laparoscopic appendectomy report against the actual video.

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
5. If verified but details need correction (e.g., inflammation grade), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For mesoappendix dissection: Confirm energy device/clips/stapler used and tissue fully divided
4. For base ligation: Count endoloops/stapler loads/clips, verify secure application
5. For division: Confirm actual transection of appendix between ligatures
6. For specimen retrieval: Confirm appendix placed in endobag and extracted
7. For irrigation: Confirm suction-irrigator used in operative field

**APPENDIX ASSESSMENT VERIFICATION (CRITICAL):**
Seek to the point where the appendix is best visualized:
1. What is the inflammation grade? (normal, mildly_inflamed, suppurative, gangrenous, perforated)
2. What is the tip position? (pelvic, retrocecal, preileal, postileal, subcecal)
3. Are there adhesions? What type?
4. Is there an abscess? Contamination?

**BASE LIGATION VERIFICATION:**
- Count EVERY endoloop/stapler firing/clip applied to the appendiceal base
- Verify stump appears secure after ligation
- Confirm adequate margin from cecum
- Flag if stump appears compromised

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
      "description": "Suppurative appendicitis in pelvic position",
      "location": "appendix",
      "inflammation_grade": "suppurative",
      "tip_position": "pelvic",
      "timestamp": "MM:SS",
      "verification_note": "Tense, distended appendix with fibrinopurulent exudate confirmed"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": null,
      "technique": "mesoappendix_dissection",
      "details": "Mesoappendix divided with Harmonic, artery controlled",
      "instruments_used": ["harmonic_scalpel"],
      "energy_device_type": "harmonic",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Complete division of mesoappendix confirmed with hemostasis"
    }}
  ],
  "verified_negative_findings": [
    "Cecum intact — no injury confirmed",
    "Terminal ileum normal — no Crohn's changes confirmed"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "Small amount of free pus in pelvis",
      "location": "pelvis",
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
  "appendix_assessment": {{
    "inflammation_grade": "suppurative",
    "tip_position": "pelvic",
    "adhesions": "filmy",
    "abscess": {{"present": false, "location": null, "size_estimate": null}},
    "contamination": "contained"
  }},
  "mesoappendix_hemostasis": {{
    "technique": "energy_device",
    "energy_device_type": "harmonic",
    "artery_controlled": true,
    "hemostasis_confirmed": true
  }},
  "base_ligation": {{
    "technique": "endoloop",
    "loop_count": 3,
    "stump_condition": "secure",
    "cecal_margin_adequate": true
  }},
  "specimen_retrieval": {{
    "method": "endobag",
    "specimen_intact": true
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null
  }},
  "contamination_management": {{
    "spillage": "none",
    "irrigation_performed": false,
    "drain_placed": false
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "44970", "description": "Laparoscopic appendectomy", "justification": "Complete laparoscopic appendectomy with secure base ligation confirmed"}}],
    "icd10_codes": [{{"code": "K35.80", "description": "Unspecified acute appendicitis", "justification": "Acutely inflamed appendix confirmed"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a laparoscopic appendectomy based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication (if apparent), port placement configuration (umbilical 10/12mm, suprapubic 5mm, LLQ 5mm — or variant)
- Include diagnostic laparoscopy findings
- Include appendix condition: inflammation grade, tip position, adhesions
- Include mesoappendix dissection technique and appendiceal artery control
- Include base ligation technique with loop/stapler/clip count
- Include appendix division and specimen retrieval method
- Mention contamination, irrigation, and drain if applicable
- Mention conversion to open if applicable
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**BASE LIGATION DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. Base ligation technique (endoloop, stapler, clips, suture)
2. Number of ligatures/stapler loads applied (e.g., "two proximal and one distal endoloops")
3. Stump condition after ligation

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (laparoscopic appendectomy)"},
        "indication": {"type": "STRING", "description": "Indication for surgery (acute appendicitis, interval appendectomy, etc.)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure including base ligation documentation"},

        # Appendix Assessment
        "appendix_assessment": {
            "type": "OBJECT",
            "description": "Appendix condition and inflammation assessment",
            "properties": {
                "inflammation_grade": {"type": "STRING"},  # normal, mildly_inflamed, suppurative, gangrenous, perforated
                "tip_position": {"type": "STRING"},  # pelvic, retrocecal, preileal, postileal, subcecal
                "adhesions": {"type": "STRING"},  # none, filmy, dense
                "abscess": {
                    "type": "OBJECT",
                    "properties": {
                        "present": {"type": "BOOLEAN"},
                        "location": {"type": "STRING"},
                        "size_estimate": {"type": "STRING"},
                    },
                },
                "contamination": {"type": "STRING"},  # contained, localized_spillage, free_pus, fecal_contamination
            },
        },

        # Mesoappendix Hemostasis
        "mesoappendix_hemostasis": {
            "type": "OBJECT",
            "description": "Mesoappendix dissection and appendiceal artery control",
            "properties": {
                "technique": {"type": "STRING"},  # energy_device, clips, stapler, combination
                "energy_device_type": {"type": "STRING"},  # harmonic, ligasure, monopolar, bipolar
                "artery_controlled": {"type": "BOOLEAN"},
                "hemostasis_confirmed": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Base Ligation
        "base_ligation": {
            "type": "OBJECT",
            "description": "Appendiceal base ligation details",
            "properties": {
                "technique": {"type": "STRING"},  # endoloop, stapler, clips, suture
                "loop_count": {"type": "INTEGER"},
                "stapler_loads": {"type": "INTEGER"},
                "stump_condition": {"type": "STRING"},  # secure, concerning, compromised
                "notes": {"type": "STRING"},
            },
        },

        # Specimen Retrieval
        "specimen_retrieval": {
            "type": "OBJECT",
            "description": "Specimen retrieval method and completeness",
            "properties": {
                "method": {"type": "STRING"},  # endobag, through_trocar
                "appendicolith_check": {"type": "BOOLEAN"},
                "specimen_intact": {"type": "BOOLEAN"},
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

        # Contamination Management
        "contamination_management": {
            "type": "OBJECT",
            "properties": {
                "spillage": {"type": "STRING"},
                "irrigation_performed": {"type": "BOOLEAN"},
                "irrigation_locations": {"type": "ARRAY", "items": {"type": "STRING"}},
                "cultures_taken": {"type": "BOOLEAN"},
                "drain_placed": {"type": "BOOLEAN"},
            },
        },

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
                    "inflammation_grade": {"type": "STRING"},
                    "tip_position": {"type": "STRING"},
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
                    "energy_device_type": {"type": "STRING"},
                    "loop_count": {"type": "INTEGER"},
                    "stapler_loads": {"type": "INTEGER"},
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
        "appendix_assessment",
        "base_ligation",
        "findings",
        "interventions",
        "billing_codes",
    ],
}
