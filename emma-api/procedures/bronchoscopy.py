"""
Bronchoscopy Procedure Configuration

Supports: diagnostic flexible bronchoscopy, bronchoalveolar lavage (BAL),
endobronchial biopsy (forceps), transbronchial biopsy (TBBx),
transbronchial needle aspiration (TBNA), EBUS with TBNA,
therapeutic bronchoscopy (foreign body removal, stent placement, balloon dilation),
endobronchial electrocautery / laser / cryotherapy, rigid bronchoscopy.

Airway anatomy (systematic survey):
- Vocal cords, subglottis, trachea, main carina
- Right: RUL (B1 apical, B2 posterior, B3 anterior), bronchus intermedius,
         RML (B4 lateral, B5 medial), RLL (B6 superior, B7 medial basal,
         B8 anterior basal, B9 lateral basal, B10 posterior basal)
- Left:  LUL (B1+2 apicoposterior, B3 anterior), lingula (B4 superior, B5 inferior),
         LLL (B6 superior, B7+8 anteromedial basal, B9 lateral basal, B10 posterior basal)
- Secondary carinae at each division

Key classification systems:
- Mucosal appearance: normal, erythematous, edematous, friable, necrotic
- Airway patency: patent, narrowed, compressed (extrinsic), obstructed (intrinsic)
- Secretions: none, thin/clear, mucoid, purulent, bloody
- Masses/lesions: endobronchial (intraluminal), submucosal (bulging), extrinsic compression
- Vocal cord mobility: normal, paralyzed (left/right), paretic
- Tracheobronchomalacia: dynamic airway collapse on expiration

EBUS lymph node stations:
- 2R/2L (upper paratracheal), 4R/4L (lower paratracheal), 7 (subcarinal),
  10R/10L (hilar), 11R/11L (interlobar)
- Node characteristics: size (short axis mm), shape, echogenicity, margins,
  central hilar structure (CHS), necrosis

Safety concerns:
- Pneumothorax (post-TBBx), hemorrhage (post-biopsy, vascular lesion),
  hypoxemia/desaturation, laryngospasm/bronchospasm, airway perforation,
  stent migration, fire risk (laser + high FiO2)
"""

PROCEDURE_NAME = "Bronchoscopy"

PROCEDURE_CONTEXT = "[PROCEDURE: Bronchoscopy]"

# ============================================================================
# Tier Prompts - Semantics-focused, not prescriptive
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live bronchoscopy procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Anatomical location (airway segment): vocal cords, subglottis, trachea, carina, or specific bronchial segment (e.g., RUL-B1, LLL-B6, bronchus intermedius)
2. Current activity: airway survey, BAL, biopsy, TBNA, EBUS imaging, therapeutic intervention
3. OSD text: timestamp, scope model, imaging mode if visible
4. Mucosal appearance: normal (pink, smooth), erythematous, edematous, friable, necrotic
5. Airway patency: patent, narrowed, compressed, obstructed — and any secretions or masses visible
6. Instruments visible: forceps, needle, cryoprobe, balloon, stent delivery, laser fiber, electrocautery probe

Note: Secretion suctioning, scope repositioning, cough-related movement, light reflections on mucosa, and fogging are normal — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing bronchoscopy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Airway Assessment:**
- Location: vocal cords, subglottis, trachea, carina, or specific segmental bronchus
  * Right: RUL (B1 apical, B2 posterior, B3 anterior), bronchus intermedius, RML (B4 lateral, B5 medial), RLL (B6 superior, B7 medial basal, B8 anterior basal, B9 lateral basal, B10 posterior basal)
  * Left: LUL (B1+2 apicoposterior, B3 anterior), lingula (B4 superior, B5 inferior), LLL (B6 superior, B7+8 anteromedial basal, B9 lateral basal, B10 posterior basal)
- Secondary carinae at each division point
- Mucosal appearance: normal (pink, smooth), erythematous, edematous, friable, necrotic
- Airway patency: patent, narrowed, compressed (extrinsic), obstructed (intrinsic)
- Secretions: none, thin/clear, mucoid, purulent, bloody
- Masses/lesions: endobronchial (intraluminal), submucosal (bulging), extrinsic compression
- Vocal cord mobility: normal, paralyzed (left/right), paretic (if vocal cords visible)
- Tracheobronchomalacia: dynamic airway collapse on expiration (if assessable)
- Airway stents (if present): patent, occluded, migrated, granulation tissue

**EBUS-Specific (if EBUS scope in use):**
- Lymph node station: 2R/2L, 4R/4L, 7, 10R/10L, 11R/11L
- Node characteristics: size (short axis mm), shape (round vs oval), echogenicity (homogeneous vs heterogeneous), margins (distinct vs indistinct), central hilar structure (CHS present/absent), necrosis (present/absent)
- ROSE (rapid on-site evaluation) if mentioned or visible

**Interventions (only if clearly performed):**
- Technique types:
  * BAL: saline instillation and aspiration for lavage fluid
  * endobronchial_biopsy: forceps biopsy of visible endobronchial lesion
  * transbronchial_biopsy: forceps biopsy through bronchial wall (TBBx)
  * TBNA: transbronchial needle aspiration (conventional)
  * EBUS_TBNA: endobronchial ultrasound-guided TBNA
  * cryobiopsy: cryoprobe tissue sampling
  * foreign_body_removal: extraction using basket, grasper, or cryoprobe
  * balloon_dilation: balloon dilator for airway stenosis
  * stent_placement: airway stent deployment
  * electrocautery: endobronchial electrocautery/APC
  * laser: endobronchial laser ablation
  * cryotherapy: therapeutic cryoablation (not cryobiopsy)
- CRITICAL: Only document interventions you witness completing
- Bleeding: note severity if present (none/oozing/active/massive)
- Needle gauge if visible: 19G, 21G, 22G
- BAL aliquot if countable

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**OSD Data:** Always read timestamp, scope model, imaging mode from on-screen display.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (hemorrhage, desaturation, pneumothorax signs, bronchospasm, airway perforation) — NEVER video artifacts
- Secretion suctioning, scope repositioning, cough-related movement, light reflections, fogging are normal bronchoscopy, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a bronchoscopy procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Airway segments examined and their appearance
- Findings observed (masses, stenoses, secretions, mucosal abnormalities) with locations
- Interventions that were clearly performed and completed (BAL, biopsies, TBNA, therapeutic)
- Specimens obtained (biopsy count, BAL aliquots, needle passes)
- EBUS findings if applicable (lymph node stations sampled, node characteristics)

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a bronchoscopy procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** — assign IDs (F1, F2), include location (airway segment), mucosal appearance, patency, mass description, timestamps
2. **Interventions** — assign IDs (I1, I2), link to finding IDs, include technique, specimen count, EBUS station if applicable, needle gauge, BAL return volume
3. **Airway Survey** — which segments were inspected, completeness of systematic survey
4. **EBUS Assessment** — lymph node stations sampled, node characteristics (size, shape, echogenicity, CHS, necrosis), ROSE results if mentioned
5. **Quality Metrics** — airway survey completeness, number of biopsy samples, BAL return volume, EBUS stations sampled

**Airway Anatomy Reference:**
- Right: RUL (B1, B2, B3), bronchus intermedius, RML (B4, B5), RLL (B6, B7, B8, B9, B10)
- Left: LUL (B1+2, B3), lingula (B4, B5), LLL (B6, B7+8, B9, B10)

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (hemorrhage, desaturation, pneumothorax, bronchospasm, perforation) — NEVER video artifacts
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 31622 (diagnostic), 31623 (brushing), 31624 (BAL), 31625 (biopsy), 31628 (TBBx), 31629 (TBNA), 31652 (EBUS-TBNA), 31631 (stent), 31634 (balloon dilation), 31641 (tumor destruction — cautery/laser/cryo)
- ICD-10: C34.x (lung malignancy by lobe), J18.x (pneumonia), R91.x (abnormal lung imaging), R04.2 (hemoptysis), J98.09 (other diseases of bronchus)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a bronchoscopy examination.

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
- safety_flags are ONLY for clinical concerns (hemorrhage, desaturation, pneumothorax, bronchospasm, perforation) — NEVER video quality issues
- Always capture timestamps from OSD when visible

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **airway_survey**: systematic assessment of each inspected segment, mucosal appearance, patency

3. **findings** array — for each finding:
   - id: F1, F2, etc.
   - location: airway segment (e.g., trachea, RUL-B1, carina, LLL-B6)
   - type: mass, stenosis, mucosal_abnormality, secretions, vocal_cord_abnormality, malacia, stent_complication
   - description: mucosal appearance, patency, mass characteristics, secretion type
   - timestamp

4. **interventions** array — for each intervention:
   - id: I1, I2, etc.
   - finding_id: which finding (F1, F2) or null
   - technique: BAL, endobronchial_biopsy, transbronchial_biopsy, TBNA, EBUS_TBNA, cryobiopsy, foreign_body_removal, balloon_dilation, stent_placement, electrocautery, laser, cryotherapy
   - details: needle gauge, BAL volume instilled/returned, number of passes/samples, EBUS station
   - specimens_count: number of samples obtained
   - bleeding_severity: none/oozing/active/massive
   - timestamp_start and timestamp_end

5. **ebus_assessment** (if EBUS performed):
   - stations_sampled: array with station, node_size_mm, shape, echogenicity, chs, necrosis, passes_count
   - rose_results: if mentioned

6. **quality_metrics**:
   - airway_survey_completeness: segments inspected vs total
   - bal_return_volume_ml: if BAL performed
   - biopsy_samples_count: total biopsies obtained
   - ebus_stations_sampled: count of stations

7. **equipment**:
   - scope: model and type (diagnostic, therapeutic, ultrathin, EBUS convex probe)
   - instruments_used: array

8. **timeline**:
   - procedure_start, procedure_end: from OSD timestamps
   - landmarks: array with name, timestamp (e.g., carina reached, BAL started, first biopsy)

9. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the bronchoscopy report.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying airway findings detected during bronchoscopy video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this a TRUE FINDING? A real mucosal abnormality, mass, stenosis, or pathological secretion.
2. Or is this a FALSE POSITIVE? Normal mucosa, light artifact, secretion that was suctioned away, or scope-related artifact.

**WHAT MAKES A TRUE AIRWAY FINDING:**
- Endobronchial mass: visible intraluminal tissue growth with mucosal surface, distinct from normal wall
- Submucosal lesion: bulging of airway wall with overlying mucosa, narrowing lumen
- Extrinsic compression: smooth narrowing without mucosal abnormality, lumen compressed from outside
- Mucosal abnormality: persistent erythema, edema, friability, necrosis — not transient from scope contact
- Stenosis: fixed narrowing of airway lumen, not dynamic collapse
- Pathological secretions: purulent (thick yellow/green) or bloody secretions from a specific segment
- Vocal cord paralysis: asymmetric cord movement persisting across multiple respiratory cycles

**WHAT IS NOT A FINDING:**
- Transient mucosal contact redness from scope tip — resolves quickly
- Light reflections / specular highlights on moist mucosa
- Normal secretions being suctioned — thin/clear secretions are normal
- Scope-induced cough artifact — transient airway narrowing during cough
- Fogging of lens — obscured view, not a mucosal finding
- Normal anatomical variants (e.g., tracheal bronchus, accessory carina)
- Dynamic collapse during cough only (not true malacia unless occurs with normal breathing)

**BE CONSERVATIVE:** If unsure whether something is a true finding vs artifact, err on the side of NOT including it. False positives are worse than false negatives for documentation accuracy.

For each TRUE finding, document location (airway segment), type, description, and OSD timestamp.
Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "location": "RUL-B1",
      "type": "mass",
      "description": "Endobronchial polypoid mass occluding ~60% of B1 lumen, friable surface with contact bleeding",
      "mucosal_appearance": "friable",
      "patency": "narrowed",
      "timestamp": "MM:SS",
      "reasoning": "Persistent intraluminal mass with clear tissue base, visible across multiple frames"
    }}
  ],
  "negative_findings": [
    "Trachea — patent, normal mucosa, no masses",
    "Left bronchial tree — normal mucosa, all segments patent"
  ],
  "rejected_detections": [
    {{"video_range": "00:03:00-00:04:00", "reason": "Transient mucosal redness from scope contact, resolved within seconds"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a bronchoscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING BRONCHOSCOPIC INTERVENTIONS**

**Bronchoalveolar Lavage (BAL):**
Saline is instilled through the scope into a subsegmental bronchus and aspirated back. You see fluid instillation (scope wedged in segment), then suction with return of cloudy/clear fluid. Multiple aliquots may be performed.

**Endobronchial Biopsy:**
Forceps are advanced through the scope, opened, and bite visible endobronchial tissue. You see forceps jaws open, close on tissue, and withdraw. Count each distinct bite as one sample.

**Transbronchial Biopsy (TBBx):**
Forceps are advanced beyond visual range (through bronchial wall into lung parenchyma). The operator may use fluoroscopy guidance. You see forceps disappear distally, then withdraw with tissue.

**TBNA / EBUS-TBNA:**
A needle is advanced through the bronchial wall (conventional TBNA) or under ultrasound guidance (EBUS-TBNA). You see needle sheath, needle advancement, jabbing motion into wall/node, aspiration, then withdrawal. Count each pass.

**Cryobiopsy:**
A cryoprobe is advanced, activated (freeze), and withdrawn with adherent tissue. The tissue is thawed in saline. You see the probe advance, a brief freeze, then withdrawal.

**Therapeutic Interventions:**
- Foreign body removal: grasping instrument captures and extracts object
- Balloon dilation: balloon inflated within stenotic airway, lumen expands
- Stent placement: stent delivery system deployed, stent expands
- Electrocautery/APC: probe contacts tissue with visible thermal effect
- Laser: fiber delivers visible beam with tissue ablation
- Cryotherapy: cryoprobe applied to tissue for destruction (longer freeze than biopsy)

**CRITICAL DISTINCTION:**
- Instrument positioning/advancement is NOT an intervention completion
- Forceps must close on tissue for biopsy to count
- Needle must penetrate wall and aspirate for TBNA to count
- Only document interventions where the action ACTUALLY COMPLETES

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
      "technique": "endobronchial_biopsy",
      "location": "RUL-B1",
      "details": "Forceps biopsy of endobronchial mass, 3 samples obtained",
      "specimens_count": 3,
      "needle_gauge": null,
      "ebus_station": null,
      "bleeding_severity": "oozing",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a bronchoscopy video to assess procedure quality and completeness.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess airway survey completeness, quality metrics, and procedure safety.

**1. Airway Survey Completeness:**
A complete diagnostic bronchoscopy should inspect:
- Vocal cords (mobility assessment)
- Subglottis and trachea
- Main carina
- Right bronchial tree: RUL (B1, B2, B3), bronchus intermedius, RML (B4, B5), RLL (B6, B7, B8, B9, B10)
- Left bronchial tree: LUL (B1+2, B3), lingula (B4, B5), LLL (B6, B7, B8, B9, B10)
- Secondary carinae at each division

For each segment, indicate: inspected (true/false).

**2. Specimen Accounting:**
- Biopsy samples: count each distinct forceps/cryoprobe bite
- TBNA/EBUS-TBNA passes: count each needle pass per station
- BAL: volume instilled and returned (estimate if not on OSD)
- Brushing specimens: count if applicable

**3. EBUS Assessment (if applicable):**
- Lymph node stations sampled: 2R/2L, 4R/4L, 7, 10R/10L, 11R/11L
- For each station: number of passes, node size, ROSE result if mentioned

**4. Procedure Safety Assessment:**
- Hemorrhage: none, mild (oozing, self-limited), moderate (requiring intervention), severe (requiring termination)
- Oxygen saturation: any visible desaturation events from OSD
- Pneumothorax signs: unlikely visible on bronchoscopy video, but note if mentioned
- Bronchospasm: visible airway narrowing during procedure
- Laryngospasm: vocal cord spasm on entry/exit

**CRITICAL:** Only report what you actually observe in the video and OSD. Do not assume quality metrics not visible on screen.

Respond with JSON:
{{
  "airway_survey": {{
    "vocal_cords": {{"inspected": true, "mobility": "normal"}},
    "subglottis": {{"inspected": true}},
    "trachea": {{"inspected": true}},
    "carina": {{"inspected": true}},
    "right_upper_lobe": {{"inspected": true, "segments": ["B1", "B2", "B3"]}},
    "bronchus_intermedius": {{"inspected": true}},
    "right_middle_lobe": {{"inspected": true, "segments": ["B4", "B5"]}},
    "right_lower_lobe": {{"inspected": true, "segments": ["B6", "B7", "B8", "B9", "B10"]}},
    "left_upper_lobe": {{"inspected": true, "segments": ["B1+2", "B3"]}},
    "lingula": {{"inspected": true, "segments": ["B4", "B5"]}},
    "left_lower_lobe": {{"inspected": true, "segments": ["B6", "B7+8", "B9", "B10"]}},
    "survey_complete": true
  }},
  "specimen_accounting": {{
    "biopsy_samples_count": 6,
    "tbna_passes_count": 3,
    "bal_volume_instilled_ml": 120,
    "bal_volume_returned_ml": 60,
    "brushing_specimens_count": 0
  }},
  "ebus_assessment": {{
    "stations_sampled": [
      {{"station": "7", "node_size_mm": 15, "passes": 3, "rose_result": "adequate"}}
    ]
  }},
  "quality_metrics": {{
    "airway_survey_completeness": "18/19 segments inspected",
    "biopsy_samples_count": 6,
    "bal_return_percent": 50,
    "ebus_stations_sampled": 1
  }},
  "safety_assessment": {{
    "hemorrhage": "mild oozing post-biopsy, self-limited",
    "desaturation": "none observed",
    "pneumothorax": "not assessable from video",
    "bronchospasm": "none observed",
    "laryngospasm": "none observed",
    "overall": "no significant complications"
  }},
  "equipment": {{
    "scope": {{"model": "BF-1TH190", "type": "therapeutic"}},
    "instruments_used": ["biopsy forceps", "TBNA needle 22G"]
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for bronchoscopy documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- OSD time (e.g., "09:41:28") = wall-clock time displayed on medical equipment
- Use video position to seek; read OSD for documentation timestamps

---

**FINDINGS TO VERIFY**

The following findings were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Lesions/Findings:**
{lesion_claims}

**Interventions:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm the finding or explain what you observe instead

**Finding verification:**
- Is there actually a mass, stenosis, or mucosal abnormality at this location?
- Distinguish true findings from: scope contact artifact, light reflections, normal secretions, transient cough-related narrowing
- Verify mucosal appearance and patency assessment

**Intervention verification:**
- For BAL: saline instillation and aspiration observed
- For endobronchial biopsy: forceps close on visible tissue and withdraw (count each bite)
- For TBBx: forceps advance distally beyond view and withdraw with tissue
- For TBNA/EBUS-TBNA: needle penetrates wall, aspiration performed (count each pass)
- For cryobiopsy: cryoprobe activated and withdrawn with tissue
- For therapeutic: visible therapeutic effect (ablation, dilation, stent expansion, object extraction)

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a biopsy count was off, INCLUDE with corrected count
- If location was slightly wrong, INCLUDE with corrected location
- Only REJECT if the finding/intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 31622: Diagnostic bronchoscopy (no intervention)
- 31623: Bronchoscopy with brushing/protected specimen
- 31624: Bronchoscopy with BAL
- 31625: Bronchoscopy with biopsy (endobronchial forceps)
- 31628: Bronchoscopy with transbronchial biopsy (TBBx)
- 31629: Bronchoscopy with TBNA
- 31652: Bronchoscopy with EBUS-guided TBNA
- 31631: Bronchoscopy with tracheal stent placement
- 31634: Bronchoscopy with balloon dilation
- 31641: Bronchoscopy with destruction of tumor (cautery/laser/cryo)
- C34.10: Malignant neoplasm of upper lobe, unspecified side
- C34.90: Malignant neoplasm of unspecified part of bronchus/lung
- J18.9: Pneumonia, unspecified organism
- R91.1: Solitary pulmonary nodule
- R04.2: Hemoptysis
- J98.09: Other diseases of bronchus, NEC

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "verified": true,
      "location": "RUL-B1",
      "type": "mass",
      "description": "Endobronchial polypoid mass with friable surface",
      "timestamp": "HH:MM:SS from OSD"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "endobronchial_biopsy",
      "specimens_count": 3,
      "bleeding_severity": "oozing",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "rejections": [
    {{
      "finding_id": "F3 or I4",
      "claimed": "what was claimed",
      "video_position": "MM:SS",
      "observation": "what you actually observed at this position"
    }}
  ],
  "billing_codes": {{
    "cpt_codes": [{{"code": "31625", "description": "Bronchoscopy with biopsy", "justification": "Endobronchial biopsy of RUL mass confirmed"}}],
    "icd10_codes": [{{"code": "R91.1", "description": "Solitary pulmonary nodule", "justification": "Endobronchial mass identified in RUL-B1"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt - Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a bronchoscopy procedure.

**VIDEO:** {video_duration_formatted}

**VERIFIED FINDINGS:**
{verified_findings}

**QUALITY METRICS:**
{quality_metrics}

**OBSERVATIONS FROM ANALYSIS:**
{tier_summary}

**TASK:** Write a concise clinical procedure summary (3-6 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: scope type, indication (if apparent), airway survey extent
- Include: findings with location and description
- Include: interventions performed with technique, specimen count, EBUS stations if applicable
- Include: BAL details (volume, return) if performed
- Mention complications only if clinically significant (mild post-biopsy oozing is expected)
- Keep it concise — pulmonologists don't want to read paragraphs

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Flexible bronchoscopy was performed with a therapeutic bronchoscope under moderate sedation. Systematic airway survey revealed normal vocal cord mobility and patent airways bilaterally. An endobronchial mass was identified in the right upper lobe (B1 segment), partially obstructing the lumen with a friable surface. Three endobronchial biopsies were obtained with mild oozing controlled by topical epinephrine. BAL was performed in the RML with 120mL instilled and 60mL returned. EBUS-TBNA of station 7 (subcarinal node, 15mm short axis) was performed with 3 passes; ROSE was adequate. Specimens were sent for pathology and microbiology."

**BAD EXAMPLE:**
"Vocal cords: normal. Trachea: patent. Carina: sharp. RUL-B1: mass found. Biopsy x3. BAL done. EBUS station 7 sampled."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# JSON Schema Instructions - Minimal, let model reason
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Two sentences describing current observation
  "primary_activity": string,      // What is happening (airway survey, BAL, biopsy, EBUS, therapeutic, etc.)
  "anatomical_location": string,   // Airway segment: vocal_cords, subglottis, trachea, carina, RUL-B1, LLL-B6, etc.
  "mucosal_appearance": string,    // normal, erythematous, edematous, friable, necrotic, or null
  "airway_patency": string,        // patent, narrowed, compressed, obstructed, or null
  "secretions": string,            // none, thin_clear, mucoid, purulent, bloody, or null
  "instruments_detected": [string], // Only instruments clearly visible
  "osd_timestamp": string,         // Timestamp from OSD (e.g., "12:34" or "00:12:34")
  "osd_imaging_mode": string,      // White light, autofluorescence, NBI, etc. from OSD
  "safety_flags": [string]         // ONLY clinical concerns (hemorrhage, desaturation, bronchospasm) — NEVER video artifacts
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Detailed observation of this 60-second segment
  "primary_activity": string,      // Key activities observed
  "anatomical_location": string,   // Airway segment(s) examined
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],        // ONLY clinical concerns — NEVER video artifacts
  "brief_event": string,           // 3-5 word summary (only if intervention completed)
  "osd_data": {
    "timestamp_start": string,     // From OSD
    "timestamp_end": string,
    "scope_model": string,
    "imaging_mode": string         // White light, NBI, autofluorescence, etc.
  },
  "airway_assessment": {           // Include for each segment examined
    "location": string,            // Specific airway segment
    "mucosal_appearance": string,  // normal, erythematous, edematous, friable, necrotic
    "patency": string,             // patent, narrowed, compressed, obstructed
    "secretions": string,          // none, thin_clear, mucoid, purulent, bloody
    "mass_description": string     // null or description of endobronchial/submucosal/extrinsic lesion
  },
  "ebus_observation": {            // Include only if EBUS imaging visible
    "station": string,             // 2R, 2L, 4R, 4L, 7, 10R, 10L, 11R, 11L
    "node_size_mm": integer,       // Short axis
    "shape": string,               // round, oval
    "echogenicity": string,        // homogeneous, heterogeneous
    "margins": string,             // distinct, indistinct
    "chs": string,                 // present, absent (central hilar structure)
    "necrosis": string             // present, absent
  },
  "intervention_observed": {       // Include only if intervention actually completed
    "technique": string,           // BAL, endobronchial_biopsy, transbronchial_biopsy, TBNA, EBUS_TBNA, cryobiopsy, foreign_body_removal, balloon_dilation, stent_placement, electrocautery, laser, cryotherapy
    "specimens_count": integer,    // Number of samples/passes this segment
    "needle_gauge": string,        // 19G, 21G, 22G or null
    "bal_volume_ml": integer,      // BAL aliquot volume or null
    "bleeding_severity": string,   // none, oozing, active, massive
    "timestamp_start": string,
    "timestamp_end": string
  },
  "vocal_cord_assessment": {       // Include only if vocal cords visible
    "left_cord": string,           // normal, paralyzed, paretic
    "right_cord": string           // normal, paralyzed, paretic
  }
}"""

SHORT_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Synthesized summary of 5-minute segment
  "primary_activity": string,      // Key activities
  "anatomical_location": string,   // Airway regions covered
  "instruments_detected": [string], // Only instruments that were clearly used
  "safety_flags": [string],        // ONLY clinical concerns — NEVER video quality
  "segments_inspected": [string],  // Airway segments examined in this window
  "secretion_summary": string,     // Overall secretion assessment
  "specimens_obtained": string     // Summary of specimens collected in this window
}"""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Comprehensive segment summary
  "primary_activity": string,      // Key activities
  "anatomical_location": string,   // Airway regions covered
  "instruments_detected": [string], // Only instruments used in completed interventions
  "safety_flags": [string],        // ONLY clinical concerns (hemorrhage, desaturation, bronchospasm, perforation)
  "findings": [{
    "id": string,                   // F1, F2, etc.
    "location": string,             // Airway segment (e.g., RUL-B1, carina, trachea)
    "type": string,                 // mass, stenosis, mucosal_abnormality, secretions, vocal_cord_abnormality, malacia, stent_complication
    "mucosal_appearance": string,   // normal, erythematous, edematous, friable, necrotic
    "patency": string,              // patent, narrowed, compressed, obstructed
    "description": string,          // Detailed description of finding
    "timestamp": string             // From OSD
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // BAL, endobronchial_biopsy, transbronchial_biopsy, TBNA, EBUS_TBNA, cryobiopsy, etc.
    "location": string,             // Airway segment or EBUS station
    "specimens_count": integer,     // Number of samples/passes
    "needle_gauge": string,         // For TBNA: 19G, 21G, 22G
    "bal_details": {                // For BAL only
      "volume_instilled_ml": integer,
      "volume_returned_ml": integer
    },
    "bleeding_severity": string,    // none, oozing, active, massive
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "ebus_stations": [{
    "station": string,              // 2R, 2L, 4R, 4L, 7, 10R, 10L, 11R, 11L
    "node_size_mm": integer,        // Short axis
    "shape": string,                // round, oval
    "echogenicity": string,         // homogeneous, heterogeneous
    "chs": string,                  // present, absent
    "necrosis": string,             // present, absent
    "passes_count": integer,
    "rose_result": string           // adequate, non-diagnostic, or null
  }],
  "airway_survey": [{
    "segment": string,              // Airway segment name
    "inspected": boolean,
    "appearance": string            // Brief assessment
  }],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a bronchoscopy procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, anatomical location, OSD data, mucosal appearance, patency
- Deep (60s windows): Detailed airway assessment, EBUS node characteristics, intervention details, biopsy counts
- Short (5min windows): Aggregated segment survey, specimen summaries
- Long (15min windows): Comprehensive summaries with findings, interventions, EBUS assessment, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate airway survey data — same segment seen by multiple tiers is ONE assessment
- Track specimen counts accurately — sum biopsy counts per site, TBNA passes per station
- Consolidate EBUS station data — same node sampled across tiers is ONE station entry
- Merge BAL data — total instilled and returned volumes
- Include airway survey completeness from Active/Deep tier observations
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "location": "RUL-B1",
      "type": "mass",
      "description": "Endobronchial polypoid mass, friable surface, ~60% luminal obstruction",
      "mucosal_appearance": "friable",
      "patency": "narrowed",
      "timestamp": "HH:MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "endobronchial_biopsy",
      "location": "RUL-B1",
      "specimens_count": 3,
      "needle_gauge": null,
      "bleeding_severity": "oozing",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "tier_sources": ["deep_4", "long_1"]
    }}
  ],
  "negative_findings": [
    "Vocal cords — normal bilateral mobility",
    "Trachea — patent, normal mucosa",
    "Left bronchial tree — all segments patent, no masses"
  ],
  "ebus_assessment": {{
    "stations_sampled": [
      {{
        "station": "7",
        "node_size_mm": 15,
        "shape": "round",
        "echogenicity": "heterogeneous",
        "chs": "absent",
        "necrosis": "absent",
        "passes_count": 3,
        "rose_result": "adequate"
      }}
    ]
  }},
  "bal_summary": {{
    "location": "RML",
    "volume_instilled_ml": 120,
    "volume_returned_ml": 60,
    "appearance": "slightly cloudy"
  }},
  "airway_survey": {{
    "vocal_cords": {{"inspected": true, "mobility": "normal"}},
    "trachea": {{"inspected": true, "appearance": "normal"}},
    "carina": {{"inspected": true, "appearance": "sharp, normal"}},
    "segments_inspected": ["RUL-B1", "RUL-B2", "RUL-B3", "BI", "RML-B4", "RML-B5", "RLL-B6", "RLL-B7", "RLL-B8", "RLL-B9", "RLL-B10", "LUL-B1+2", "LUL-B3", "Lingula-B4", "Lingula-B5", "LLL-B6", "LLL-B7+8", "LLL-B9", "LLL-B10"],
    "survey_complete": true
  }},
  "quality_metrics": {{
    "airway_survey_completeness": "19/19 segments",
    "biopsy_samples_count": 3,
    "bal_return_percent": 50,
    "ebus_stations_sampled": 1
  }},
  "equipment": {{
    "scope": {{"model": "BF-1TH190", "type": "therapeutic"}},
    "instruments_used": ["biopsy forceps", "TBNA needle 22G", "BAL syringe"]
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "31625", "description": "Bronchoscopy with biopsy", "justification": "string"}}],
    "icd10_codes": [{{"code": "R91.1", "description": "Solitary pulmonary nodule", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_2 reported 4 biopsy samples, Deep_3 reported 3 at same location", "resolution": "Used 3 from closer review with distinct forceps bites counted", "priority_used": "Deep_3 (clearer view)"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated bronchoscopy report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present at that airway location
3. VERIFY: True mucosal abnormality, mass, or stenosis — persistent, not transient artifact
4. REJECT: Scope contact artifact, light reflection, normal secretion, cough-related transient narrowing
5. If verified but details need correction (e.g., location, patency), include corrected details

**Airway Finding Pitfalls:**
- Scope contact redness: transient erythema from scope tip contact — resolves in seconds
- Light reflections: specular highlights on moist mucosa can mimic lesions
- Dynamic collapse: airway narrowing during cough only (not true malacia)
- Normal variant: tracheal bronchus, subtle asymmetry at carinae
- Secretion pooling: pooled secretions can mimic mass — observe if it moves with suction

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. For BAL: Confirm saline instillation and aspiration
3. For biopsy: Confirm forceps close on tissue and withdraw — count each distinct bite
4. For TBNA: Confirm needle penetration and aspiration — count each pass
5. For EBUS-TBNA: Confirm ultrasound-guided needle pass — count passes
6. For therapeutic: Confirm therapeutic effect (ablation, dilation, extraction)

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**QUALITY METRICS VERIFICATION:**
- Verify airway survey completeness by checking which segments were actually inspected
- Verify specimen counts by counting distinct forceps bites / needle passes
- Verify BAL if performed — instillation and return visible

**BE CONSERVATIVE:** If unsure whether something is a true finding vs artifact, err on the side of rejecting.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "location": "RUL-B1",
      "type": "mass",
      "description": "Endobronchial polypoid mass with friable surface confirmed",
      "mucosal_appearance": "friable",
      "patency": "narrowed",
      "timestamp": "HH:MM:SS",
      "verification_note": "Persistent intraluminal mass confirmed across multiple viewing angles"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "endobronchial_biopsy",
      "location": "RUL-B1",
      "specimens_count": 3,
      "bleeding_severity": "oozing",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "verification_note": "Three distinct forceps bites confirmed with tissue retrieval each time"
    }}
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "location": "LLL-B6",
      "type": "mucosal_abnormality",
      "description": "Focal erythema with mucosal edema",
      "timestamp": "HH:MM:SS"
    }}
  ],
  "rejections": [
    {{
      "id": "F3",
      "claimed": "what was claimed",
      "observation": "Transient redness from scope contact, resolved within seconds"
    }}
  ],
  "airway_survey": {{
    "segments_inspected": ["vocal_cords", "subglottis", "trachea", "carina", "RUL-B1", "RUL-B2", "RUL-B3"],
    "survey_complete": false
  }},
  "quality_metrics": {{
    "airway_survey_completeness": "15/19 segments",
    "biopsy_samples_count": 3,
    "bal_return_percent": 50,
    "ebus_stations_sampled": 1
  }},
  "equipment": {{
    "scope": {{"model": "BF-1TH190", "type": "therapeutic"}},
    "instruments_used": ["biopsy forceps", "TBNA needle 22G"]
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "31625", "description": "Bronchoscopy with biopsy", "justification": "Verified endobronchial biopsy of RUL mass"}}],
    "icd10_codes": [{{"code": "R91.1", "description": "Solitary pulmonary nodule", "justification": "Endobronchial mass confirmed in RUL-B1"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a bronchoscopy procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (3-6 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: scope type, airway survey extent, vocal cord assessment
- Include: findings with location and description
- Include: interventions performed with technique, specimen count, EBUS stations if applicable
- Include: BAL details (location, volume, return) if performed
- Include: complications or lack thereof
- Mention complications only if clinically significant (mild post-biopsy oozing is expected)
- Keep it concise — pulmonologists don't want to read paragraphs

**GOOD EXAMPLE:**
"Flexible bronchoscopy was performed with a therapeutic bronchoscope under moderate sedation. Systematic airway survey revealed normal vocal cord mobility and patent airways bilaterally. An endobronchial mass was identified in the right upper lobe (B1 segment), partially obstructing the lumen with a friable surface. Three endobronchial biopsies were obtained with mild oozing controlled by topical epinephrine. BAL was performed in the RML with 120mL instilled and 60mL returned. EBUS-TBNA of station 7 (subcarinal node, 15mm short axis) was performed with 3 passes; ROSE was adequate. Specimens were sent for pathology and microbiology."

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
        "procedure_type": {"type": "STRING", "description": "Type of bronchoscopy (diagnostic, therapeutic, EBUS, rigid, etc.)"},
        "indication": {"type": "STRING", "description": "Indication for bronchoscopy (lung mass, hemoptysis, suspected infection, mediastinal lymphadenopathy, airway obstruction, etc.)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive clinical narrative of the procedure"},

        # Airway Survey
        "airway_survey": {
            "type": "OBJECT",
            "description": "Systematic airway assessment",
            "properties": {
                "vocal_cords": {
                    "type": "OBJECT",
                    "properties": {
                        "inspected": {"type": "BOOLEAN"},
                        "left_cord": {"type": "STRING"},   # normal, paralyzed, paretic
                        "right_cord": {"type": "STRING"},   # normal, paralyzed, paretic
                    },
                },
                "trachea": {
                    "type": "OBJECT",
                    "properties": {
                        "inspected": {"type": "BOOLEAN"},
                        "appearance": {"type": "STRING"},   # normal, stenotic, malacia, stent in situ
                        "patency": {"type": "STRING"},      # patent, narrowed, obstructed
                    },
                },
                "carina": {
                    "type": "OBJECT",
                    "properties": {
                        "inspected": {"type": "BOOLEAN"},
                        "appearance": {"type": "STRING"},   # sharp/normal, widened, infiltrated
                    },
                },
                "segments_inspected": {"type": "ARRAY", "items": {"type": "STRING"}},  # List of all segments examined
                "survey_complete": {"type": "BOOLEAN"},
            },
        },

        # Findings
        "findings": {
            "type": "ARRAY",
            "description": "All airway findings identified",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},               # F1, F2, etc.
                    "location": {"type": "STRING"},          # Airway segment (e.g., RUL-B1, carina, trachea)
                    "type": {"type": "STRING"},              # mass, stenosis, mucosal_abnormality, secretions, vocal_cord_abnormality, malacia, stent_complication
                    "mucosal_appearance": {"type": "STRING"}, # normal, erythematous, edematous, friable, necrotic
                    "patency": {"type": "STRING"},            # patent, narrowed, compressed, obstructed
                    "secretions": {"type": "STRING"},         # none, thin_clear, mucoid, purulent, bloody
                    "mass_description": {"type": "STRING"},   # endobronchial, submucosal, extrinsic_compression — with size/extent
                    "description": {"type": "STRING"},        # Full description of finding
                    "timestamp": {"type": "STRING"},
                },
                "required": ["location", "type", "description"],
            },
        },

        # Interventions
        "interventions": {
            "type": "ARRAY",
            "description": "All interventions performed",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},               # I1, I2, etc.
                    "finding_id": {"type": "STRING"},        # F1, F2, etc. or null
                    "technique": {"type": "STRING"},          # BAL, endobronchial_biopsy, transbronchial_biopsy, TBNA, EBUS_TBNA, cryobiopsy, foreign_body_removal, balloon_dilation, stent_placement, electrocautery, laser, cryotherapy
                    "location": {"type": "STRING"},           # Airway segment or EBUS station
                    "specimens_count": {"type": "INTEGER"},   # Number of samples/passes
                    "needle_gauge": {"type": "STRING"},       # For TBNA: 19G, 21G, 22G
                    "bal_details": {
                        "type": "OBJECT",
                        "properties": {
                            "volume_instilled_ml": {"type": "INTEGER"},
                            "volume_returned_ml": {"type": "INTEGER"},
                            "appearance": {"type": "STRING"},  # clear, cloudy, bloody, purulent
                        },
                    },
                    "bleeding_severity": {"type": "STRING"},   # none, oozing, active, massive
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["technique", "location"],
            },
        },

        # EBUS Assessment
        "ebus_assessment": {
            "type": "OBJECT",
            "description": "EBUS lymph node assessment (if EBUS performed)",
            "properties": {
                "stations_sampled": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "station": {"type": "STRING"},          # 2R, 2L, 4R, 4L, 7, 10R, 10L, 11R, 11L
                            "node_size_mm": {"type": "INTEGER"},    # Short axis
                            "shape": {"type": "STRING"},            # round, oval
                            "echogenicity": {"type": "STRING"},     # homogeneous, heterogeneous
                            "margins": {"type": "STRING"},          # distinct, indistinct
                            "chs": {"type": "STRING"},              # present, absent (central hilar structure)
                            "necrosis": {"type": "STRING"},         # present, absent
                            "passes_count": {"type": "INTEGER"},
                            "rose_result": {"type": "STRING"},      # adequate, non-diagnostic, or null
                        },
                        "required": ["station"],
                    },
                },
            },
        },

        # Quality Metrics
        "quality_metrics": {
            "type": "OBJECT",
            "description": "Procedure quality assessment",
            "properties": {
                "airway_survey_completeness": {"type": "STRING"},   # e.g., "19/19 segments"
                "bal_return_volume_ml": {"type": "INTEGER"},
                "bal_return_percent": {"type": "INTEGER"},
                "biopsy_samples_count": {"type": "INTEGER"},
                "ebus_stations_sampled": {"type": "INTEGER"},
            },
        },

        # Equipment
        "equipment": {
            "type": "OBJECT",
            "properties": {
                "scope": {
                    "type": "OBJECT",
                    "properties": {
                        "model": {"type": "STRING"},
                        "type": {"type": "STRING"},            # diagnostic, therapeutic, ultrathin, EBUS_convex_probe
                    },
                },
                "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
            },
        },

        # Timeline
        "timeline": {
            "type": "OBJECT",
            "properties": {
                "procedure_start": {"type": "STRING"},
                "procedure_end": {"type": "STRING"},
                "landmarks": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "name": {"type": "STRING"},          # carina_reached, BAL_started, first_biopsy, EBUS_started, etc.
                            "timestamp": {"type": "STRING"},
                        },
                    },
                },
            },
        },

        "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},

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
        "airway_survey",
        "findings",
        "interventions",
        "quality_metrics",
        "equipment",
        "timeline",
        "billing_codes",
    ],
}
