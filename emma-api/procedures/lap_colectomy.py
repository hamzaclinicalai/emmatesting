"""
Laparoscopic Colectomy Procedure Configuration

Supports:
- Laparoscopic right hemicolectomy (with/without intracorporeal anastomosis)
- Laparoscopic left hemicolectomy
- Laparoscopic sigmoid colectomy
- Laparoscopic low anterior resection (LAR)
- Laparoscopic total/subtotal colectomy
- Hand-assisted laparoscopic colectomy (HALS)

Key quality metrics:
- Lymph node harvest (minimum 12 for oncologic resections)
- CME (complete mesocolic excision) plane quality
- TME quality (for rectal — complete, near-complete, incomplete)
- Proximal/distal margin adequacy
- Anastomotic leak test result (air insufflation, ICG)
- Ureteral identification and protection
"""

PROCEDURE_NAME = "Laparoscopic Colectomy"

PROCEDURE_CONTEXT = "[PROCEDURE: Laparoscopic colectomy]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live laparoscopic colectomy.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (port placement, diagnostic laparoscopy, mobilization, vascular pedicle ligation, mesenteric dissection, bowel transection, specimen extraction, anastomosis, leak test, drain placement, wound closure)
2. Anatomical structures visible (colon segments, mesentery, ureters, duodenum, spleen, omentum, Toldt's fascia, iliac vessels, gonadal vessels, autonomic nerves)
3. Surgical approach (medial-to-lateral vs lateral-to-medial mobilization, high tie vs low tie)
4. Instruments visible (graspers, Maryland dissector, Harmonic, LigaSure, endo-GIA stapler, Hem-o-lok clips, suction-irrigator, circular stapler, wound protector, specimen bag)
5. Any safety concerns (ureteral injury, duodenal injury, splenic injury, vascular injury, inadvertent enterotomy, autonomic nerve injury)

Note: Cautery smoke, lens fogging, bowel peristalsis, and stapler firing sounds are normal — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing laparoscopic colectomy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Dissection:**
- Operative phase: port placement, diagnostic laparoscopy, mobilization, vascular pedicle identification/ligation, mesenteric dissection, bowel transection, extraction, anastomosis, leak test, closure
- Colon segment involved: cecum, ascending, hepatic flexure, transverse, splenic flexure, descending, sigmoid, rectum
- Mobilization approach: medial-to-lateral or lateral-to-medial, Toldt's fascia plane
- Critical structures identified: ureters, duodenum, spleen, gonadal vessels, iliac vessels, hypogastric nerves

**Vascular Pedicle Assessment:**
If vascular pedicle is being addressed:
1. Which vessel? (ileocolic, right colic, middle colic, IMA, IMV, left colic, sigmoid branches, superior rectal)
2. Ligation method (Hem-o-lok clips, endo-GIA vascular load, Harmonic, LigaSure)
3. High tie vs low tie (distance from aortic origin)
4. Lymph node dissection at vascular root?

**Ureteral Protection:**
- Is the ureter identified? Left ureter at IMA takedown? Right ureter at ileocolic pedicle?
- Peristalsis visible confirming ureteral identification?

**Anastomosis (if applicable):**
- Type: intracorporeal vs extracorporeal
- Technique: stapled (endo-GIA, circular/EEA) vs hand-sewn
- Colorectal anastomosis: EEA stapler size, donuts integrity
- Leak test performed? Method (air insufflation with saline-filled pelvis, ICG)?

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (ureteral injury, vascular injury, splenic injury, duodenal injury, bowel injury, anastomotic leak, autonomic nerve injury) — NEVER video artifacts
- Cautery smoke, lens fogging, bowel peristalsis, and camera repositioning are normal laparoscopic findings, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a laparoscopic colectomy.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phase progression
- Mobilization progress (medial-to-lateral vs lateral-to-medial, which attachments taken down)
- Vascular pedicle status (which vessels ligated, method, high vs low tie)
- Ureteral identification status (left, right, or both)
- Mesenteric dissection plane (Toldt's fascia, CME plane)
- Bowel transection and margin assessment
- Anastomosis details (type, technique, leak test)
- Instrument usage patterns
- Cumulative safety assessment

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a laparoscopic colectomy.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Operative Phase Progression** — which phases were completed in this segment
2. **Procedure Type** — right hemicolectomy, left hemicolectomy, sigmoid colectomy, LAR, total/subtotal colectomy, HALS
3. **Findings** — assign IDs (F1, F2), include pathology (cancer, diverticular disease, IBD), tumor characteristics if visible
4. **Mobilization** — medial-to-lateral vs lateral-to-medial, Toldt's fascia plane, flexure takedown (hepatic, splenic)
5. **Vascular Pedicles** — assign IDs (V1, V2), vessel name, ligation method, high/low tie, lymph node station
6. **Interventions** — assign IDs (I1, I2), link to finding IDs, include stapler loads, clip counts, energy device usage
7. **Critical Structure Protection** — ureter identification (left/right), duodenum (right colectomy), spleen (splenic flexure), autonomic nerves (left/sigmoid/rectal)
8. **Anastomosis** — type (intracorporeal/extracorporeal), technique (stapled/hand-sewn), stapler details, donuts integrity, leak test method and result
9. **Oncologic Assessment** — margin adequacy, lymph node harvest, CME plane quality, TME grade (if rectal), no-touch technique
10. **Specimen Extraction** — site (Pfannenstiel, periumbilical, enlarged port), wound protector used
11. **Safety Assessment** — ureteral injury, vascular injury, splenic injury, duodenal injury, anastomotic leak, enterotomy, autonomic nerve injury

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (ureteral injury, vascular injury, splenic injury, duodenal injury, anastomotic leak, enterotomy, nerve injury, positive margins) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 44204 (lap colectomy partial with anastomosis), 44205 (with removal of terminal ileum), 44206 (with colostomy), 44207 (colorectal anastomosis — LAR), 44208 (coloproctostomy), 44210 (lap total colectomy), 44213 (splenic flexure mobilization add-on)
- ICD-10: C18.x (malignant neoplasm colon by segment), C19 (rectosigmoid), C20 (rectum), K57.x (diverticular disease), K51.x (ulcerative colitis), K50.x (Crohn's disease)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a laparoscopic colectomy.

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
- safety_flags are ONLY for clinical concerns (ureteral injury, vascular injury, splenic injury, duodenal injury, anastomotic leak, enterotomy, nerve injury) — NEVER video quality issues

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **procedure_type**: Specific colectomy type (right hemicolectomy, left hemicolectomy, sigmoid colectomy, LAR, total colectomy, subtotal colectomy, HALS)

3. **mobilization_assessment**:
   - approach (string): medial-to-lateral, lateral-to-medial, or combined
   - toldt_fascia_plane (boolean): Dissection along embryologic Toldt's fascia plane
   - flexure_takedown (string): hepatic, splenic, both, or none
   - notes (string): Additional mobilization observations

4. **vascular_pedicles** array — for each pedicle ligated:
   - id: V1, V2, etc.
   - vessel_name: ileocolic, right colic, middle colic, IMA, IMV, left colic, sigmoid branches, superior rectal
   - ligation_method: hem-o-lok clips, endo-GIA vascular load, Harmonic, LigaSure
   - high_tie (boolean): Whether high ligation at origin was performed
   - lymph_node_station (boolean): Lymph nodes at vascular root harvested
   - timestamp: From video

5. **critical_structure_protection**:
   - left_ureter_identified (boolean)
   - right_ureter_identified (boolean)
   - duodenum_protected (boolean): For right colectomy
   - spleen_protected (boolean): For splenic flexure mobilization
   - autonomic_nerves_preserved (boolean): Hypogastric plexus (left/sigmoid/rectal)
   - notes (string)

6. **anastomosis_assessment**:
   - performed (boolean)
   - type (string): intracorporeal or extracorporeal
   - technique (string): stapled_endo_gia, stapled_eea, hand_sewn
   - stapler_details (string): Stapler type, size, loads used
   - donuts_integrity (boolean or null): For EEA stapler
   - leak_test_performed (boolean)
   - leak_test_method (string): air_insufflation, ICG, or null
   - leak_test_result (string): negative, positive, or null
   - notes (string)

7. **oncologic_assessment** (if cancer suspected):
   - lymph_node_harvest_adequate (boolean or null): Minimum 12 nodes
   - proximal_margin_adequate (boolean or null)
   - distal_margin_adequate (boolean or null)
   - cme_plane_quality (string): complete, near-complete, incomplete, or null
   - tme_grade (string): complete, near-complete, incomplete, or null (for rectal)
   - no_touch_technique (boolean)
   - notes (string)

8. **specimen_extraction**:
   - extraction_site (string): Pfannenstiel, periumbilical, enlarged port site, or null
   - wound_protector_used (boolean)
   - specimen_bag_used (boolean)

9. **findings** array — for each finding:
   - id: F1, F2, etc.
   - description: Detailed finding
   - location: Anatomical location (colon segment)
   - classification: Cancer type/stage, diverticular disease severity, IBD characteristics
   - timestamp: From video

10. **interventions** array — for each intervention:
    - id: I1, I2, etc.
    - finding_id: Which finding (F1, F2) or null
    - technique: Mobilization, vascular ligation, bowel transection, anastomosis, etc.
    - details: Stapler loads, clip counts, energy device used
    - instruments_used: Array of instruments
    - timestamp_start and timestamp_end

11. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the medical record.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during laparoscopic colectomy video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Colon Cancer:**
- Mass lesion visible on serosal surface, wall thickening, fixation to adjacent structures
- Mesenteric lymphadenopathy (enlarged, firm lymph nodes)
- Tumor location by colon segment (cecum, ascending, hepatic flexure, transverse, splenic flexure, descending, sigmoid, rectum)
- Serosal involvement (T4a), invasion into adjacent organs (T4b)

**Diverticular Disease:**
- Thickened sigmoid colon wall, hypertrophied muscle
- Diverticula visible on serosal surface
- Phlegmon, abscess cavity, fistula tract
- Stricture causing proximal dilatation

**Inflammatory Bowel Disease:**
- Creeping fat (Crohn's), mesenteric thickening
- Serosal inflammation, skip lesions
- Stricture, fistula

**Normal Anatomy — Do NOT Report as Pathology:**
- Normal mesenteric fat (not creeping fat)
- Normal lymph nodes (small, soft)
- Normal appendices epiploicae
- Normal peritoneal reflections
- Omental adhesions from prior surgery (document but not pathology)

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Sigmoid colon mass with serosal involvement",
      "location": "sigmoid_colon",
      "classification": "colon_cancer_T3",
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Firm mass with serosal puckering and enlarged mesenteric lymph nodes"
    }}
  ],
  "negative_findings": [
    "No peritoneal carcinomatosis identified",
    "No liver surface metastases visible",
    "No small bowel involvement"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal mesenteric fat, not creeping fat"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a laparoscopic colectomy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING COLECTOMY INTERVENTIONS**

**Mobilization:**
- Medial-to-lateral: Incise peritoneum at vascular pedicle, develop plane on Toldt's fascia, lift colon off retroperitoneum
- Lateral-to-medial: Incise white line of Toldt, mobilize colon medially, identify ureter/gonadal vessels
- Flexure takedown: Division of hepatocolic or splenocolic ligament, omental detachment

**Vascular Pedicle Ligation:**
- Identify vessel at its origin (for high tie/oncologic)
- Ligation with Hem-o-lok clips (typically 2 proximal, 1 distal), endo-GIA vascular load, or energy device
- Count EACH distinct clip/staple application
- Verify correct vessel (ileocolic vs SMA, IMA vs left colic)

**Bowel Transection:**
- Endo-GIA stapler with appropriate load (blue/green for bowel, white/tan for thin tissue)
- Proximal and distal transection points
- Margin adequacy assessment

**Anastomosis:**
- Intracorporeal: Endo-GIA side-to-side, common enterotomy closure (stapled or hand-sewn)
- Extracorporeal: Through extraction incision, stapled or hand-sewn
- Colorectal (EEA): Anvil placement, circular stapler introduction transanally, firing, donut inspection
- Leak test: Air insufflation with saline-filled pelvis, or ICG perfusion assessment

**Specimen Extraction:**
- Pfannenstiel incision, periumbilical extension, or enlarged port site
- Wound protector placement
- Specimen retrieval in bag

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
      "technique": "vascular_ligation",
      "details": "IMA ligated with 2 proximal Hem-o-lok clips, high tie at origin",
      "instruments_used": ["hem_o_lok_clip_applier"],
      "vessel_ligated": "IMA",
      "high_tie": true,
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a laparoscopic colectomy video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess mobilization quality, vascular pedicle management, critical structure protection, anastomosis integrity, and oncologic adequacy.

**1. Mobilization Assessment:**
- Approach: medial-to-lateral, lateral-to-medial, or combined
- Toldt's fascia plane identified and maintained?
- Flexure takedown completeness (hepatic flexure for right, splenic flexure for left/sigmoid/LAR)
- Adequate mobilization for tension-free anastomosis?

**2. Vascular Pedicle Management:**
- Each vessel identified and named
- Ligation method for each (clips, stapler, energy)
- High tie performed for oncologic resections?
- Central lymph node station cleared?

**3. Critical Structure Protection:**
- Left ureter identified at IMA/sigmoid? (peristalsis confirmed?)
- Right ureter identified at ileocolic pedicle?
- Duodenum identified and protected (right colectomy/hepatic flexure)?
- Spleen protected during splenic flexure mobilization?
- Autonomic nerves (hypogastric plexus) preserved during left/sigmoid/rectal dissection?

**4. Anastomosis Assessment:**
- Type: intracorporeal vs extracorporeal
- Technique: stapled (endo-GIA, EEA) vs hand-sewn
- For EEA: stapler size, donuts complete and intact?
- Leak test performed? Method and result?
- Tissue quality at anastomosis (blood supply, tension, contamination)

**5. Oncologic Quality (if applicable):**
- CME plane: complete (mesocolic plane intact), near-complete (minor tears), incomplete (significant tears/cuts into tumor)
- TME grade (for rectal): complete, near-complete, incomplete mesorectal excision
- High ligation of vascular pedicle at origin
- Adequate lymph node harvest territory
- Proximal/distal margin assessment
- No-touch technique observed?

**6. Specimen Extraction:**
- Extraction site: Pfannenstiel, periumbilical, enlarged port
- Wound protector used?
- Specimen oriented for pathology?

**CRITICAL:** Only report what you actually observe. Do not assume oncologic adequacy if it cannot be clearly confirmed in the video.

Respond with JSON:
{{
  "mobilization_assessment": {{
    "approach": "medial_to_lateral",
    "toldt_fascia_plane": true,
    "flexure_takedown": "splenic",
    "adequate_mobilization": true,
    "notes": "Complete medial-to-lateral mobilization with good Toldt's fascia plane"
  }},
  "vascular_pedicles": [
    {{
      "vessel": "IMA",
      "ligation_method": "hem_o_lok_clips",
      "high_tie": true,
      "central_lymph_nodes_cleared": true,
      "timestamp": "MM:SS"
    }}
  ],
  "critical_structure_protection": {{
    "left_ureter_identified": true,
    "right_ureter_identified": false,
    "duodenum_protected": null,
    "spleen_protected": true,
    "autonomic_nerves_preserved": true,
    "notes": "Left ureter identified with peristalsis at IMA takedown"
  }},
  "anastomosis_assessment": {{
    "performed": true,
    "type": "intracorporeal",
    "technique": "stapled_endo_gia",
    "stapler_details": "Endo-GIA 60mm blue load, common enterotomy closed with 60mm blue load",
    "donuts_integrity": null,
    "leak_test_performed": true,
    "leak_test_method": "air_insufflation",
    "leak_test_result": "negative",
    "notes": "Tension-free, well-vascularized anastomosis"
  }},
  "oncologic_assessment": {{
    "cme_plane_quality": "complete",
    "tme_grade": null,
    "high_ligation": true,
    "margin_assessment": "Adequate proximal and distal margins",
    "no_touch_technique": true,
    "notes": "Complete mesocolic excision with high IMA tie"
  }},
  "specimen_extraction": {{
    "extraction_site": "Pfannenstiel",
    "wound_protector_used": true,
    "specimen_oriented": true
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "mobilization_start": "HH:MM:SS",
    "vascular_pedicle_ligation": "HH:MM:SS",
    "bowel_transection": "HH:MM:SS",
    "anastomosis_start": "HH:MM:SS",
    "leak_test": "HH:MM:SS",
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

RECONCILIATION_PROMPT = """You are the final verification step for laparoscopic colectomy documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Colon cancer: Confirm mass, serosal involvement, lymphadenopathy
- Diverticular disease: Confirm wall thickening, diverticula, phlegmon/abscess
- IBD: Confirm creeping fat, serosal inflammation, stricture
- Normal variants vs pathology distinction

**Intervention verification:**
- Mobilization: Confirm plane development along Toldt's fascia
- Vascular ligation: Count clips/staple lines, verify correct vessel, confirm high/low tie
- Bowel transection: Confirm staple lines, margin adequacy
- Anastomosis: Confirm technique (stapled vs hand-sewn), leak test performance and result
- Extraction: Confirm extraction site, wound protector, specimen bag

**Critical structure protection verification:**
- Ureter identified? (peristalsis visible?)
- Duodenum identified and protected? (right colectomy)
- Spleen intact? (splenic flexure mobilization)
- Autonomic nerves preserved? (left/sigmoid/rectal)

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a clip count was off by one but ligation clearly occurred, INCLUDE with corrected count
- Only REJECT if the intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 44204: Laparoscopic colectomy, partial, with anastomosis
- 44205: Laparoscopic colectomy, partial, with removal of terminal ileum with ileocolostomy
- 44206: Laparoscopic colectomy, partial, with colostomy
- 44207: Laparoscopic colectomy, partial, with colorectal anastomosis (LAR)
- 44208: Laparoscopic colectomy, partial, with coloproctostomy (low pelvic anastomosis)
- 44210: Laparoscopic total colectomy
- 44213: Laparoscopic mobilization of splenic flexure (add-on)
- C18.0-C18.9: Malignant neoplasm of colon (by segment: cecum .0, appendix .1, ascending .2, hepatic flexure .3, transverse .4, splenic flexure .5, descending .6, sigmoid .7, overlapping .8, unspecified .9)
- C19: Malignant neoplasm of rectosigmoid junction
- C20: Malignant neoplasm of rectum
- K57.x: Diverticular disease of intestine
- K51.x: Ulcerative colitis
- K50.x: Crohn's disease

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Sigmoid colon mass with mesenteric lymphadenopathy",
      "location": "sigmoid_colon",
      "classification": "colon_cancer",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "vascular_ligation_IMA",
      "details": "High ligation of IMA with 2 proximal Hem-o-lok clips, 1 distal clip",
      "clip_count": 3,
      "vessel": "IMA",
      "high_tie": true,
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "No peritoneal carcinomatosis identified",
    "No liver surface metastases visible",
    "Ureters identified bilaterally with peristalsis",
    "Spleen intact after splenic flexure mobilization"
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
    "cpt_codes": [{{"code": "44207", "description": "Laparoscopic colectomy with colorectal anastomosis", "justification": "Complete laparoscopic low anterior resection with stapled colorectal anastomosis"}}],
    "icd10_codes": [{{"code": "C18.7", "description": "Malignant neoplasm of sigmoid colon", "justification": "Sigmoid colon mass confirmed intraoperatively"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a laparoscopic colectomy.

**VIDEO:** {video_duration_formatted}

**VERIFIED FINDINGS:**
{verified_findings}

**QUALITY METRICS:**
{quality_metrics}

**OBSERVATIONS FROM ANALYSIS:**
{tier_summary}

**TASK:** Write a concise clinical procedure summary (6-12 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication (cancer, diverticular disease, IBD, polyp not amenable to endoscopic removal)
- Include: procedure type (right hemicolectomy, sigmoid colectomy, LAR, etc.)
- Include: port placement, patient positioning (Trendelenburg, lateral tilt)
- Include: mobilization approach (medial-to-lateral vs lateral-to-medial) and plane (Toldt's fascia)
- Include: vascular pedicle management (which vessels, high/low tie, ligation method)
- Include: critical structure identification (ureters, duodenum, spleen, autonomic nerves)
- Include: bowel transection details (stapler loads, margin assessment)
- Include: specimen extraction site and wound protector use
- Include: anastomosis details (type, technique, stapler size if EEA)
- Include: leak test method and result
- Include: drain placement if applicable
- Mention oncologic metrics if cancer (lymph node harvest territory, CME/TME quality, margins)
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Laparoscopic sigmoid colectomy was performed for sigmoid colon adenocarcinoma. The patient was placed in modified lithotomy with steep Trendelenburg and right lateral tilt. After port placement and diagnostic laparoscopy confirming no peritoneal disease or liver metastases, medial-to-lateral mobilization was performed. The IMA was identified at its origin and ligated with Hem-o-lok clips (high tie) with central lymph node clearance. The IMV was similarly ligated. The left ureter was identified and preserved with visible peristalsis. Splenic flexure was mobilized to achieve adequate colonic length. The rectum was transected with an endo-GIA stapler at the level of the sacral promontory with adequate distal margin. The specimen was extracted through a Pfannenstiel incision with wound protector. A 29mm EEA circular stapled colorectal anastomosis was performed with complete donuts. Air leak test with saline-filled pelvis was negative. No drain was placed. Estimated blood loss was minimal."

**BAD EXAMPLE:**
"Lap colectomy done. Bowel removed. Anastomosis created. No complications."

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
  "primary_activity": string,       // What is happening (mobilization, vascular ligation, transection, anastomosis, etc.)
  "anatomical_location": string,    // Region: cecum, ascending_colon, hepatic_flexure, transverse_colon, splenic_flexure, descending_colon, sigmoid_colon, rectum, mesentery, pelvis
  "operative_phase": string,        // port_placement, diagnostic_laparoscopy, mobilization, vascular_ligation, mesenteric_dissection, bowel_transection, extraction, anastomosis, leak_test, drain_placement, closure
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string]          // ONLY clinical concerns (ureteral injury, vascular injury, splenic injury, duodenal injury, anastomotic leak, enterotomy, nerve injury) — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Detailed observation of this 60-second segment
  "primary_activity": string,       // Key activities observed
  "anatomical_location": string,    // Region: cecum, ascending, hepatic_flexure, transverse, splenic_flexure, descending, sigmoid, rectum, mesentery, pelvis
  "operative_phase": string,        // Current operative phase
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],         // ONLY clinical concerns — NEVER video quality
  "brief_event": string,            // 3-5 word summary (only if significant event)
  "mobilization_observation": {     // Include when mobilization is occurring
    "approach": string,             // medial_to_lateral, lateral_to_medial
    "plane": string,                // toldt_fascia, presacral, mesorectal
    "structures_exposed": [string], // ureter, gonadal_vessels, duodenum, iliac_vessels
    "notes": string
  },
  "vascular_observation": {         // Include when vascular pedicle is being addressed
    "vessel": string,               // ileocolic, right_colic, middle_colic, IMA, IMV, left_colic, sigmoid_branches, superior_rectal
    "ligation_method": string,      // hem_o_lok, endo_gia_vascular, harmonic, ligasure
    "high_tie": boolean,
    "clip_count": integer,
    "notes": string
  },
  "ureter_observation": {           // Include when ureter is being identified
    "side": string,                 // left, right, bilateral
    "peristalsis_confirmed": boolean,
    "location_relative_to": string  // IMA_takedown, sigmoid_mesentery, ileocolic_pedicle, pelvic_brim
  },
  "anastomosis_observation": {      // Include when anastomosis is being performed
    "type": string,                 // intracorporeal, extracorporeal
    "technique": string,            // stapled_endo_gia, stapled_eea, hand_sewn
    "stapler_size": string,         // 25mm, 29mm, 33mm (for EEA)
    "donuts_integrity": boolean,
    "leak_test": string             // not_performed, air_negative, air_positive, ICG_perfused
  },
  "intervention_observed": {        // Include only if intervention actually completed
    "technique": string,            // mobilization, vascular_ligation, bowel_transection, anastomosis, extraction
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
  "mobilization_progress": {        // Running mobilization assessment
    "approach": string,
    "toldt_plane_maintained": boolean,
    "structures_protected": [string]
  },
  "vascular_pedicles_addressed": [{ // Vessels ligated in this window
    "vessel": string,
    "method": string,
    "high_tie": boolean
  }],
  "ureter_status": {
    "left_identified": boolean,
    "right_identified": boolean
  }
}"""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Comprehensive segment summary
  "primary_activity": string,       // Key activities
  "anatomical_location": string,    // Regions covered
  "procedure_type": string,         // right_hemicolectomy, left_hemicolectomy, sigmoid_colectomy, LAR, total_colectomy, subtotal_colectomy, HALS
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                   // F1, F2, etc.
    "description": string,          // Detailed finding description
    "location": string,             // Colon segment
    "classification": string,       // Cancer, diverticular, IBD, polyp, etc.
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // mobilization, vascular_ligation, bowel_transection, anastomosis, extraction
    "details": string,              // Specifics (stapler loads, clip counts, vessel name, ligation type)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "mobilization_assessment": {
    "approach": string,
    "toldt_fascia_plane": boolean,
    "flexure_takedown": string,     // hepatic, splenic, both, none
    "notes": string
  },
  "vascular_pedicles": [{
    "vessel": string,
    "ligation_method": string,
    "high_tie": boolean,
    "lymph_node_station": boolean,
    "timestamp": string
  }],
  "critical_structure_protection": {
    "left_ureter_identified": boolean,
    "right_ureter_identified": boolean,
    "duodenum_protected": boolean,
    "spleen_protected": boolean,
    "autonomic_nerves_preserved": boolean,
    "notes": string
  },
  "anastomosis_assessment": {
    "performed": boolean,
    "type": string,
    "technique": string,
    "donuts_integrity": boolean,
    "leak_test_performed": boolean,
    "leak_test_result": string,
    "notes": string
  },
  "oncologic_assessment": {
    "cme_plane_quality": string,
    "tme_grade": string,
    "high_ligation": boolean,
    "margin_assessment": string,
    "no_touch_technique": boolean
  },
  "specimen_extraction": {
    "extraction_site": string,
    "wound_protector_used": boolean,
    "specimen_bag_used": boolean
  },
  "negative_findings": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a laparoscopic colectomy into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, operative phase, instruments, anatomy
- Deep (60s windows): Detailed dissection progress, vascular pedicle assessment, ureter identification, anastomosis details
- Short (5min windows): Aggregated phase progression, cumulative mobilization/vascular/ureter status, safety assessment
- Long (15min windows): Comprehensive summaries with findings, interventions, oncologic assessment, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate vascular pedicle observations across tiers — determine which vessels were ligated, method, high/low tie
- Consolidate ureter identification status (left, right, both)
- Determine procedure type from most detailed observations
- Consolidate anastomosis details (type, technique, leak test)
- Include negative findings (structures examined and found normal)
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "procedure_type": "sigmoid_colectomy",
  "findings": [
    {{
      "id": "F1",
      "description": "Sigmoid colon mass with mesenteric lymphadenopathy",
      "location": "sigmoid_colon",
      "classification": "colon_cancer",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": null,
      "technique": "vascular_ligation",
      "details": "High ligation of IMA with 2 proximal Hem-o-lok clips",
      "instruments_used": ["hem_o_lok_clip_applier"],
      "vessel": "IMA",
      "high_tie": true,
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_8", "long_1"]
    }}
  ],
  "negative_findings": [
    "No peritoneal carcinomatosis",
    "No liver metastases visible on surface inspection",
    "Ureters identified bilaterally with peristalsis",
    "Spleen intact"
  ],
  "mobilization_assessment": {{
    "approach": "medial_to_lateral",
    "toldt_fascia_plane": true,
    "flexure_takedown": "splenic",
    "adequate_mobilization": true,
    "notes": "Complete medial-to-lateral mobilization of left colon with splenic flexure takedown"
  }},
  "vascular_pedicles": [
    {{
      "vessel": "IMA",
      "ligation_method": "hem_o_lok_clips",
      "high_tie": true,
      "central_lymph_nodes_cleared": true,
      "clip_count": 3,
      "timestamp": "MM:SS"
    }},
    {{
      "vessel": "IMV",
      "ligation_method": "hem_o_lok_clips",
      "high_tie": true,
      "central_lymph_nodes_cleared": false,
      "clip_count": 3,
      "timestamp": "MM:SS"
    }}
  ],
  "critical_structure_protection": {{
    "left_ureter_identified": true,
    "right_ureter_identified": false,
    "duodenum_protected": null,
    "spleen_protected": true,
    "autonomic_nerves_preserved": true,
    "notes": "Left ureter identified with peristalsis at IMA takedown. Hypogastric nerves preserved."
  }},
  "anastomosis_assessment": {{
    "performed": true,
    "type": "intracorporeal",
    "technique": "stapled_eea",
    "stapler_size": "29mm",
    "donuts_integrity": true,
    "leak_test_performed": true,
    "leak_test_method": "air_insufflation",
    "leak_test_result": "negative",
    "notes": "29mm EEA colorectal anastomosis with complete donuts, negative air leak test"
  }},
  "oncologic_assessment": {{
    "cme_plane_quality": "complete",
    "tme_grade": null,
    "high_ligation": true,
    "margin_assessment": "Adequate proximal and distal margins",
    "no_touch_technique": true,
    "lymph_node_harvest_territory": "IMA origin to sigmoid mesentery"
  }},
  "specimen_extraction": {{
    "extraction_site": "Pfannenstiel",
    "wound_protector_used": true,
    "specimen_bag_used": true
  }},
  "instruments_detected": ["grasper", "maryland_dissector", "harmonic", "hem_o_lok_clip_applier", "endo_gia_stapler", "eea_stapler", "suction_irrigator", "wound_protector", "specimen_bag"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "44207", "description": "Lap colectomy with colorectal anastomosis", "justification": "string"}}, {{"code": "44213", "description": "Splenic flexure mobilization add-on", "justification": "string"}}],
    "icd10_codes": [{{"code": "C18.7", "description": "Malignant neoplasm of sigmoid colon", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_5 reported lateral-to-medial approach, Long_1 reported medial-to-lateral", "resolution": "Used medial-to-lateral per Long tier (more context)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated laparoscopic colectomy report against the actual video.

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
5. If verified but details need correction, include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For vascular ligation: Count clips/staple lines, verify correct vessel, confirm high/low tie
4. For bowel transection: Confirm staple line, verify margin adequacy
5. For anastomosis: Confirm technique, stapler firing, donuts (if EEA), leak test
6. For mobilization: Confirm plane (Toldt's fascia), structures exposed

**VASCULAR PEDICLE VERIFICATION (CRITICAL):**
For each claimed vascular ligation:
1. Seek to timestamp — is the correct vessel being addressed?
2. Count clips or confirm stapler firing
3. Is this truly a high tie (at aortic origin) or a low tie?
4. Were central lymph nodes cleared?

**CRITICAL STRUCTURE VERIFICATION:**
- Ureter: Was peristalsis actually visible confirming ureteral identification?
- Duodenum: Was it clearly identified and swept away (right colectomy)?
- Spleen: Any inadvertent injury during splenic flexure mobilization?
- Autonomic nerves: Was the hypogastric plexus preserved?

**ANASTOMOSIS VERIFICATION:**
- Confirm technique matches claim (stapled vs hand-sewn, intracorporeal vs extracorporeal)
- For EEA: Confirm stapler size, firing, donut inspection
- Leak test: Confirm method and result as claimed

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
      "description": "Sigmoid colon mass with serosal involvement",
      "location": "sigmoid_colon",
      "classification": "colon_cancer",
      "timestamp": "MM:SS",
      "verification_note": "Mass with serosal puckering confirmed, enlarged mesenteric nodes visible"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": null,
      "technique": "vascular_ligation",
      "details": "High ligation of IMA with 2 proximal, 1 distal Hem-o-lok clips",
      "instruments_used": ["hem_o_lok_clip_applier"],
      "vessel": "IMA",
      "high_tie": true,
      "clip_count": 3,
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "IMA clearly identified at origin, high ligation confirmed with 3 clips"
    }}
  ],
  "verified_negative_findings": [
    "No peritoneal carcinomatosis — peritoneal surfaces inspected and clear",
    "Ureters identified bilaterally with peristalsis confirmed"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "Small mesenteric lymph node not previously reported",
      "location": "sigmoid_mesentery",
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
  "mobilization_assessment": {{
    "approach": "medial_to_lateral",
    "toldt_fascia_plane": true,
    "flexure_takedown": "splenic",
    "adequate_mobilization": true,
    "notes": "Confirmed medial-to-lateral mobilization along Toldt's fascia"
  }},
  "vascular_pedicles": [
    {{
      "vessel": "IMA",
      "ligation_method": "hem_o_lok_clips",
      "high_tie": true,
      "clip_count": 3,
      "verified_correct_vessel": true,
      "central_lymph_nodes_cleared": true,
      "timestamp": "MM:SS"
    }}
  ],
  "critical_structure_protection": {{
    "left_ureter_identified": true,
    "left_ureter_peristalsis_confirmed": true,
    "right_ureter_identified": false,
    "duodenum_protected": null,
    "spleen_protected": true,
    "autonomic_nerves_preserved": true,
    "notes": "Left ureter confirmed with peristalsis at IMA takedown"
  }},
  "anastomosis_assessment": {{
    "performed": true,
    "type": "intracorporeal",
    "technique": "stapled_eea",
    "stapler_size": "29mm",
    "donuts_integrity": true,
    "leak_test_performed": true,
    "leak_test_method": "air_insufflation",
    "leak_test_result": "negative"
  }},
  "oncologic_assessment": {{
    "cme_plane_quality": "complete",
    "tme_grade": null,
    "high_ligation": true,
    "margin_assessment": "Adequate margins confirmed",
    "no_touch_technique": true
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "44207", "description": "Lap colectomy with colorectal anastomosis", "justification": "Complete laparoscopic sigmoid colectomy with stapled colorectal anastomosis"}}],
    "icd10_codes": [{{"code": "C18.7", "description": "Malignant neoplasm of sigmoid colon", "justification": "Sigmoid colon mass confirmed intraoperatively"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a laparoscopic colectomy based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (6-12 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication (cancer, diverticular disease, IBD, polyp)
- Include: procedure type (right hemicolectomy, sigmoid colectomy, LAR, etc.)
- Include: patient positioning and port placement
- Include: mobilization approach and plane (medial-to-lateral, Toldt's fascia)
- Include: vascular pedicle management (vessels, high/low tie, method)
- Include: critical structure identification (ureters with peristalsis, duodenum, spleen, nerves)
- Include: bowel transection (stapler details, margins)
- Include: specimen extraction (site, wound protector)
- Include: anastomosis (type, technique, stapler size for EEA, donuts integrity)
- Include: leak test (method and result)
- Include: drain placement if applicable
- Mention oncologic quality if cancer (CME/TME grade, high ligation, lymph node territory)
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like an operative note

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
        "procedure_type": {"type": "STRING", "description": "Specific colectomy type (right hemicolectomy, left hemicolectomy, sigmoid colectomy, LAR, total colectomy, subtotal colectomy, HALS)"},
        "indication": {"type": "STRING", "description": "Indication for surgery (colon cancer, diverticular disease, IBD, polyp, etc.)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure"},

        # Mobilization
        "mobilization_assessment": {
            "type": "OBJECT",
            "description": "Mobilization approach and quality",
            "properties": {
                "approach": {"type": "STRING"},  # medial_to_lateral, lateral_to_medial, combined
                "toldt_fascia_plane": {"type": "BOOLEAN"},
                "flexure_takedown": {"type": "STRING"},  # hepatic, splenic, both, none
                "adequate_mobilization": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Vascular pedicles
        "vascular_pedicles": {
            "type": "ARRAY",
            "description": "All vascular pedicles ligated",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},
                    "vessel_name": {"type": "STRING"},  # ileocolic, right_colic, middle_colic, IMA, IMV, left_colic, sigmoid_branches, superior_rectal
                    "ligation_method": {"type": "STRING"},
                    "high_tie": {"type": "BOOLEAN"},
                    "lymph_node_station": {"type": "BOOLEAN"},
                    "clip_count": {"type": "INTEGER"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["vessel_name", "ligation_method"],
            },
        },

        # Critical structure protection
        "critical_structure_protection": {
            "type": "OBJECT",
            "description": "Identification and protection of critical structures",
            "properties": {
                "left_ureter_identified": {"type": "BOOLEAN"},
                "right_ureter_identified": {"type": "BOOLEAN"},
                "duodenum_protected": {"type": "BOOLEAN"},
                "spleen_protected": {"type": "BOOLEAN"},
                "autonomic_nerves_preserved": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Anastomosis
        "anastomosis_assessment": {
            "type": "OBJECT",
            "description": "Anastomosis details and integrity",
            "properties": {
                "performed": {"type": "BOOLEAN"},
                "type": {"type": "STRING"},  # intracorporeal, extracorporeal
                "technique": {"type": "STRING"},  # stapled_endo_gia, stapled_eea, hand_sewn
                "stapler_details": {"type": "STRING"},
                "donuts_integrity": {"type": "BOOLEAN"},
                "leak_test_performed": {"type": "BOOLEAN"},
                "leak_test_method": {"type": "STRING"},
                "leak_test_result": {"type": "STRING"},
                "notes": {"type": "STRING"},
            },
        },

        # Oncologic assessment
        "oncologic_assessment": {
            "type": "OBJECT",
            "description": "Oncologic quality metrics (for cancer resections)",
            "properties": {
                "lymph_node_harvest_adequate": {"type": "BOOLEAN"},
                "proximal_margin_adequate": {"type": "BOOLEAN"},
                "distal_margin_adequate": {"type": "BOOLEAN"},
                "cme_plane_quality": {"type": "STRING"},  # complete, near-complete, incomplete
                "tme_grade": {"type": "STRING"},  # complete, near-complete, incomplete (for rectal)
                "no_touch_technique": {"type": "BOOLEAN"},
                "high_ligation": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Specimen extraction
        "specimen_extraction": {
            "type": "OBJECT",
            "properties": {
                "extraction_site": {"type": "STRING"},  # Pfannenstiel, periumbilical, enlarged_port
                "wound_protector_used": {"type": "BOOLEAN"},
                "specimen_bag_used": {"type": "BOOLEAN"},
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
                    "classification": {"type": "STRING"},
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
                    "vessel": {"type": "STRING"},
                    "high_tie": {"type": "BOOLEAN"},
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
        "mobilization_assessment",
        "vascular_pedicles",
        "critical_structure_protection",
        "anastomosis_assessment",
        "findings",
        "interventions",
        "billing_codes",
    ],
}
