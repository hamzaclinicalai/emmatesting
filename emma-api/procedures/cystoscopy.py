"""
Cystoscopy Procedure Configuration

Supports:
- Diagnostic flexible cystoscopy
- Diagnostic rigid cystoscopy
- Cystoscopy with biopsy (cold cup, electrocautery)
- Cystoscopy with fulguration / cauterization
- Cystoscopy with ureteral stent placement / removal
- Cystoscopy with retrograde pyelogram
- Transurethral resection of bladder tumor (TURBT)
- Cystoscopy with botox injection
- Cystoscopy with hydrodistension
- Blue light / NBI cystoscopy (enhanced visualization)

Key quality metrics:
- Survey completeness (all bladder walls inspected)
- Detrusor muscle in specimen (TURBT — critical for staging)
- Completeness of resection (visible tumor cleared)
- Random / mapping biopsies if performed
"""

PROCEDURE_NAME = "Cystoscopy"

PROCEDURE_CONTEXT = "[PROCEDURE: Cystoscopy / TURBT]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live cystoscopy.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current phase (urethral insertion, urethral survey, bladder entry, systematic bladder survey, intervention, withdrawal)
2. Anatomical location (urethra — meatus/fossa navicularis/penile/bulbar/membranous/prostatic; bladder neck; trigone; right ureteral orifice; left ureteral orifice; anterior wall; posterior wall; dome; right lateral wall; left lateral wall; interureteric ridge; verumontanum)
3. Mucosal appearance (normal pink smooth, erythematous, edematous, trabeculated, bullous edema, lesion visible)
4. Instruments visible (flexible cystoscope, rigid cystoscope, biopsy forceps, resectoscope loop, fulguration electrode, ureteral catheter, guidewire, stent, injection needle, laser fiber)
5. Any safety concerns (perforation, hemorrhage, ureteral orifice injury, obturator reflex)

Note: Air bubbles at the dome, irrigation flow, mucus strands, and scope repositioning are normal artifacts — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing cystoscopy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Location:**
- Phase: urethral insertion, urethral survey, bladder entry, systematic bladder survey, intervention (biopsy/resection/fulguration/stent/injection), withdrawal
- Urethra: meatus, fossa navicularis, penile urethra, bulbar urethra, membranous urethra, prostatic urethra (male) or female urethra
- Bladder: neck, trigone, right ureteral orifice, left ureteral orifice, anterior wall, posterior wall, dome, right lateral wall, left lateral wall, interureteric ridge (bar)
- Male-specific: prostatic urethra, verumontanum, prostatic lobes (median, lateral)

**Mucosal Assessment:**
- Normal: pink, smooth, visible vascular pattern
- Abnormal: erythematous, edematous, trabeculated, bullous edema
- Lesions: papillary (frond-like), sessile (broad-based), flat (CIS — carcinoma in situ), ulcerated
- Size estimation (compared to scope diameter or resectoscope loop)

**Ureteral Orifice Assessment:**
- Location (orthotopic vs ectopic)
- Appearance: normal, edematous, effacing, obstructed, stent in place
- Efflux: clear urine jet visible, absent, bloody

**Blue Light / NBI (if applicable):**
- Hexaminolevulinate (HAL) fluorescence: pink/red = suspicious for malignancy
- NBI: enhanced vascular pattern
- Note false positive risk: inflammation, recent instrumentation, tangential light

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (perforation, hemorrhage, ureteral orifice injury, obturator reflex) — NEVER video artifacts
- Air bubbles, irrigation flow, mucus strands, and camera repositioning are normal cystoscopic findings, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a cystoscopy.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Anatomical regions surveyed so far (urethra segments, bladder walls, trigone, orifices)
- Mucosal findings: normal areas vs abnormalities (location, appearance, size)
- Lesion inventory: papillary, sessile, flat (CIS), ulcerated — with location and estimated size
- Ureteral orifice status (right and left): appearance, efflux
- Interventions performed: biopsy, resection, fulguration, stent placement/removal, injection
- Instruments used
- Blue light / NBI findings if applicable
- Cumulative safety assessment

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a cystoscopy.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Procedure Type** — diagnostic flexible, diagnostic rigid, TURBT, cystoscopy with biopsy, stent placement/removal, fulguration, botox injection, hydrodistension, retrograde pyelogram
2. **Urethral Survey** — meatus, fossa navicularis, penile/bulbar/membranous/prostatic urethra (male) or female urethra; strictures, false passages, prostatic enlargement
3. **Systematic Bladder Survey** — regions inspected, completeness (all walls, dome, trigone, both orifices)
4. **Findings** — assign IDs (F1, F2), include: location (specific bladder wall/region), morphology (papillary/sessile/flat/ulcerated), size, mucosal appearance, trabeculation grade (none/mild/moderate/severe), bladder capacity estimate
5. **Ureteral Orifices** — right and left: location, appearance, efflux status, stent in place
6. **Interventions** — assign IDs (I1, I2), link to finding IDs: biopsy (cold cup/hot), resection (loop), fulguration (Bugbee/rollerball), stent placement/removal, botox injection, laser treatment
7. **Blue Light / NBI** — fluorescent areas, NBI vascular patterns, correlation with white light findings
8. **Safety Assessment** — perforation risk, hemorrhage, obturator reflex events, ureteral orifice injury

**TURBT-specific quality metrics (if applicable):**
- Completeness of resection (visible tumor cleared)
- Detrusor muscle in specimen (critical for staging — must resect deep enough)
- Base cauterized after resection
- Random / mapping biopsies if performed

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (perforation, hemorrhage, obturator reflex, ureteral injury) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 52000 (cystourethroscopy), 52204 (with biopsy), 52214 (with fulguration), 52234/52235/52240 (TURBT by size <0.5cm/0.5-2cm/>2cm), 52332 (with stent insertion), 52310 (with stent removal), 52281 (with dilation), 52287 (with botox injection)
- ICD-10: C67.x (bladder malignancy by location), D09.0 (CIS bladder), N30.x (cystitis), N32.x (other bladder disorders), R31.x (hematuria)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a cystoscopy.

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
- safety_flags are ONLY for clinical concerns (perforation, hemorrhage, obturator reflex, ureteral injury) — NEVER video quality issues

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **procedure_type**: diagnostic_flexible, diagnostic_rigid, turbt, cystoscopy_with_biopsy, cystoscopy_with_fulguration, cystoscopy_with_stent_placement, cystoscopy_with_stent_removal, cystoscopy_with_retrograde_pyelogram, cystoscopy_with_botox, cystoscopy_with_hydrodistension, blue_light_cystoscopy

3. **urethral_survey**:
   - normal (boolean): No strictures or abnormalities
   - stricture (boolean): Urethral stricture identified
   - stricture_location (string): If stricture present
   - prostatic_enlargement (string): none, mild, moderate, severe (male)
   - other_findings (string): Additional urethral findings
   - notes (string)

4. **bladder_survey_completeness**:
   - anterior_wall (boolean), posterior_wall (boolean), dome (boolean)
   - right_lateral_wall (boolean), left_lateral_wall (boolean)
   - trigone (boolean), bladder_neck (boolean)
   - right_ureteral_orifice (boolean), left_ureteral_orifice (boolean)
   - survey_complete (boolean): All regions inspected
   - notes (string)

5. **bladder_assessment**:
   - trabeculation_grade (string): none, mild, moderate, severe
   - estimated_capacity (string): normal, reduced, increased
   - mucosal_appearance (string): Overall mucosal description
   - notes (string)

6. **ureteral_orifices**:
   - right: location (string), appearance (string), efflux (string), stent_present (boolean)
   - left: location (string), appearance (string), efflux (string), stent_present (boolean)

7. **findings** array - for each finding:
   - id: F1, F2, etc.
   - description: Detailed finding
   - location: Specific bladder region
   - morphology: papillary, sessile, flat_cis, ulcerated, erythematous, other
   - size_cm: Estimated size
   - blue_light_fluorescence: positive, negative, not_performed
   - timestamp: From video

8. **interventions** array - for each intervention:
   - id: I1, I2, etc.
   - finding_id: Which finding (F1, F2) or null
   - technique: biopsy_cold_cup, biopsy_hot, turbt_loop_resection, fulguration_bugbee, fulguration_rollerball, stent_placement, stent_removal, botox_injection, hydrodistension, retrograde_pyelogram, laser
   - details: Specifics (number of biopsies, resection depth, stent type)
   - instruments_used: Array of instruments
   - timestamp_start and timestamp_end

9. **turbt_quality_metrics** (if TURBT performed):
   - complete_resection (boolean): Visible tumor cleared
   - detrusor_in_specimen (boolean): Resected deep enough for staging
   - base_cauterized (boolean): Tumor base fulgurated after resection
   - mapping_biopsies_performed (boolean)
   - notes (string)

10. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the medical record.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during cystoscopy video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Bladder Tumors:**
- Papillary: Frond-like projections from mucosa, often on a stalk, waving in irrigation flow
- Sessile: Broad-based raised lesion without a stalk, irregular surface
- Flat (CIS): Erythematous, velvety patch — often subtle; may only be apparent on blue light/NBI
- Ulcerated: Mucosal defect with necrotic base

**Mucosal Abnormalities:**
- Erythema: Reddened mucosa — may be inflammation, CIS, or artifact from scope pressure
- Trabeculation: Thickened muscle bundles visible through mucosa — sign of outlet obstruction
- Bullous edema: Fluid-filled mucosal blebs — post-radiation, post-surgical, or chronic inflammation
- Papilloma: Small, delicate frond-like lesion (benign vs low-grade)

**Urethral Findings:**
- Stricture: Narrowing requiring scope manipulation or dilation to pass
- False passage: Submucosal track — usually from prior instrumentation
- Prostatic enlargement: Median/lateral lobe hypertrophy (male)

**Normal Anatomy Commonly Misidentified:**
- Interureteric ridge (bar): Normal muscular ridge between ureteral orifices — NOT a lesion
- Air bubbles at dome: Normal with patient supine — NOT pathology
- Ureteral orifice efflux: Periodic urine jets — normal
- Mucus strands: Floating mucus in irrigation — NOT tissue
- Blood-tinged irrigation after biopsy: Expected artifact — NOT active hemorrhage

**Blue Light / NBI Findings (if applicable):**
- HAL fluorescence (pink/red glow under blue light): Suspicious for malignancy — verify with white light correlation
- False positives: Inflammation, recent TURBT site, tangential light angle, prior BCG instillation
- NBI: Dense irregular vascular pattern = suspicious; normal feathery pattern = benign

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal anatomy or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Papillary tumor on right lateral wall",
      "location": "right_lateral_wall",
      "morphology": "papillary",
      "size_cm": 1.5,
      "blue_light": "positive",
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Frond-like projections visible waving in irrigation, confirmed fluorescent on blue light"
    }}
  ],
  "negative_findings": [
    "Urethra normal caliber — no strictures",
    "Trigone mucosa normal — no CIS",
    "Both ureteral orifices orthotopic with clear efflux"
  ],
  "rejected_detections": [
    {{"video_range": "00:03:00-00:03:30", "reason": "Air bubble at dome, not a lesion"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a cystoscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING CYSTOSCOPY INTERVENTIONS**

**Biopsy:**
- Cold cup biopsy: Forceps grasp mucosa and pull — tissue fragment removed
- Hot biopsy: Forceps with electrocautery — grasp, lift, cauterize base
- Count each distinct biopsy action separately
- Note location precisely (which bladder wall / region)

**TURBT (Transurethral Resection of Bladder Tumor):**
- Resectoscope loop passes through tumor tissue with cutting current
- Chips of tumor fall into bladder and are irrigated out
- Must see actual cutting/resection, not just loop positioning
- Base fulguration after resection (different from initial resection)
- Deep resection for detrusor muscle sampling (staging)

**Fulguration / Cauterization:**
- Bugbee electrode or rollerball applied to tissue with current
- Tissue whitens/chars — confirms thermal effect delivered
- Distinguish from loop resection (fulguration = surface destruction, not tissue removal)

**Stent Placement:**
- Guidewire passed through ureteral orifice under fluoroscopic guidance
- Ureteral catheter/stent advanced over guidewire
- Stent coil visible in bladder (distal J) and on fluoroscopy (proximal J in renal pelvis)

**Stent Removal:**
- Grasping forceps engage stent coil in bladder
- Stent pulled through cystoscope working channel or alongside scope

**Botox Injection:**
- Injection needle advanced through working channel
- Multiple injection sites across bladder wall (typically 20-30 sites)
- Mucosal wheal visible at injection site

**Hydrodistension:**
- Bladder filled to capacity under controlled pressure
- Glomerulations (petechial hemorrhages) visible after distension — diagnostic for interstitial cystitis
- Hunner lesion may become apparent

**Retrograde Pyelogram:**
- Ureteral catheter placed into orifice
- Contrast injected under fluoroscopy
- Image captured — not always visible on cystoscopy video alone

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
      "technique": "turbt_loop_resection",
      "details": "Loop resection of papillary tumor on right lateral wall, complete resection achieved",
      "instruments_used": ["resectoscope", "loop_electrode"],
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a cystoscopy video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess survey completeness, resection quality (if TURBT), and safety events.

**1. Systematic Bladder Survey Completeness:**
All regions should be inspected for a complete survey:
- Urethra (meatus through bladder neck)
- Bladder neck (360 degrees)
- Trigone
- Right ureteral orifice (location, appearance, efflux)
- Left ureteral orifice (location, appearance, efflux)
- Anterior wall
- Posterior wall
- Dome (air bubble typically present — normal)
- Right lateral wall
- Left lateral wall
- Interureteric ridge

**2. Bladder Assessment:**
- Trabeculation grade: none, mild, moderate, severe
- Estimated capacity: normal (~400-500mL), reduced, increased
- Overall mucosal appearance

**3. TURBT Quality Metrics (if applicable):**
- Complete resection: All visible tumor resected?
- Deep resection: Resected into detrusor muscle (deep muscle fibers visible at base)?
- Base cauterized: Tumor bed fulgurated after resection?
- Separate deep biopsy: Taken from tumor base for staging?
- Random/mapping biopsies: Additional biopsies from other regions?
- Obturator reflex management: Lateral wall tumors — any leg adduction events?

**4. Blue Light / NBI Assessment (if applicable):**
- All fluorescent areas biopsied/resected?
- Correlation between white light and blue light findings?
- False positives identified (inflammation vs malignancy)?

**5. Safety Events:**
- Perforation: Extraperitoneal (fat visible) vs intraperitoneal (peritoneal contents visible)
- Hemorrhage: Controlled vs requiring additional intervention
- Obturator reflex: Sudden leg adduction during lateral wall resection — perforation risk
- Ureteral orifice injury: Resection/fulguration near orifice
- Urethral injury: False passage, stricture traversal

**CRITICAL:** Only report what you actually observe. Do not assume a complete survey if regions cannot be clearly confirmed in the video.

Respond with JSON:
{{
  "bladder_survey_completeness": {{
    "urethra": true,
    "bladder_neck": true,
    "trigone": true,
    "right_ureteral_orifice": true,
    "left_ureteral_orifice": true,
    "anterior_wall": true,
    "posterior_wall": true,
    "dome": true,
    "right_lateral_wall": true,
    "left_lateral_wall": true,
    "interureteric_ridge": true,
    "survey_complete": true,
    "notes": "All regions systematically inspected"
  }},
  "bladder_assessment": {{
    "trabeculation_grade": "none",
    "estimated_capacity": "normal",
    "mucosal_appearance": "Normal pink smooth mucosa with visible vascular pattern throughout"
  }},
  "ureteral_orifices": {{
    "right": {{"location": "orthotopic", "appearance": "normal", "efflux": "clear_jet_visible", "stent_present": false}},
    "left": {{"location": "orthotopic", "appearance": "normal", "efflux": "clear_jet_visible", "stent_present": false}}
  }},
  "turbt_quality_metrics": {{
    "applicable": false,
    "complete_resection": null,
    "detrusor_in_specimen": null,
    "base_cauterized": null,
    "separate_deep_biopsy": null,
    "mapping_biopsies": null,
    "obturator_reflex_events": null,
    "notes": null
  }},
  "blue_light_nbi": {{
    "performed": false,
    "fluorescent_areas_addressed": null,
    "white_light_correlation": null,
    "false_positives_identified": null,
    "notes": null
  }},
  "safety_events": {{
    "perforation": false,
    "perforation_type": null,
    "hemorrhage": false,
    "hemorrhage_details": null,
    "obturator_reflex": false,
    "ureteral_orifice_injury": false,
    "urethral_injury": false,
    "notes": null
  }},
  "timeline": {{
    "scope_insertion": "HH:MM:SS",
    "bladder_entry": "HH:MM:SS",
    "survey_start": "HH:MM:SS",
    "intervention_start": "HH:MM:SS",
    "intervention_end": "HH:MM:SS",
    "scope_withdrawal": "HH:MM:SS"
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for cystoscopy documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Bladder tumors: Confirm morphology (papillary fronds vs sessile mass vs flat CIS vs ulceration), location on specific bladder wall, estimated size
- Mucosal abnormalities: Confirm erythema, trabeculation, edema — distinguish from scope pressure artifact or tangential lighting
- Urethral findings: Confirm stricture, prostatic enlargement, false passage
- Blue light/NBI: Confirm fluorescence pattern and correlation with white light

**Intervention verification:**
- Biopsy: Confirm forceps grasping tissue and removing specimen — count distinct biopsy actions
- TURBT: Confirm loop resection through tumor — chips visible, progressive tumor removal
- Fulguration: Confirm electrode contact with tissue and thermal effect (whitening/charring)
- Stent placement: Confirm guidewire in orifice, stent advancement, coil visible
- Stent removal: Confirm grasping and extraction of stent
- Botox: Confirm needle penetration and injection (mucosal wheal)
- Hydrodistension: Confirm bladder distension and glomerulations post-distension

**Survey completeness verification:**
- Were ALL bladder regions systematically inspected?
- Were BOTH ureteral orifices identified and evaluated?
- Was the urethra inspected during insertion and/or withdrawal?

**TURBT quality verification (if applicable):**
- Was resection complete (no residual visible tumor)?
- Was deep muscle visible at resection base (detrusor for staging)?
- Was the base cauterized after resection?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a biopsy location was slightly off but biopsy clearly occurred, INCLUDE with corrected location
- Only REJECT if the finding/intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 52000: Cystourethroscopy (diagnostic)
- 52204: Cystourethroscopy with biopsy
- 52214: Cystourethroscopy with fulguration
- 52234: Cystourethroscopy with TURBT, small (<0.5cm)
- 52235: Cystourethroscopy with TURBT, medium (0.5-2cm)
- 52240: Cystourethroscopy with TURBT, large (>2cm)
- 52332: Cystourethroscopy with ureteral stent insertion
- 52310: Cystourethroscopy with stent removal
- 52281: Cystourethroscopy with dilation
- 52287: Cystourethroscopy with botox injection
- C67.0-C67.9: Bladder malignancy by location (C67.0 trigone, C67.1 dome, C67.2 lateral wall, C67.3 anterior wall, C67.4 posterior wall, C67.5 bladder neck, C67.8 overlapping, C67.9 unspecified)
- D09.0: Carcinoma in situ of bladder
- N30.x: Cystitis (N30.0 acute, N30.1 interstitial, N30.4 irradiation)
- N32.x: Other bladder disorders (N32.0 obstruction, N32.81 overactive bladder)
- R31.x: Hematuria (R31.0 gross, R31.1 microscopic, R31.9 unspecified)

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Papillary tumor on right lateral wall",
      "location": "right_lateral_wall",
      "morphology": "papillary",
      "size_cm": 1.5,
      "blue_light": "positive",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "turbt_loop_resection",
      "details": "Complete loop resection of papillary tumor, detrusor visible at base",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Urethra normal caliber — no strictures or false passages",
    "Trigone mucosa normal — no CIS",
    "Both ureteral orifices orthotopic with clear efflux",
    "Remaining bladder mucosa normal"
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
    "cpt_codes": [{{"code": "52235", "description": "TURBT, medium (0.5-2cm)", "justification": "Complete resection of 1.5cm papillary tumor on right lateral wall with detrusor in specimen"}}],
    "icd10_codes": [{{"code": "C67.2", "description": "Malignant neoplasm of lateral wall of bladder", "justification": "Papillary tumor right lateral wall, blue light positive, resected"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a cystoscopy.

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
- Include: indication (if apparent), scope type (flexible vs rigid vs resectoscope)
- Include urethral survey findings (normal vs stricture vs prostatic enlargement)
- Include systematic bladder survey findings — document what was normal AND abnormal
- For each lesion: location (specific wall), morphology, estimated size
- For TURBT: completeness of resection, detrusor muscle in specimen, base cauterized
- Include ureteral orifice assessment (both sides — appearance, efflux)
- Include blue light / NBI findings if applicable
- Include trabeculation grade and bladder capacity if assessed
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**SURVEY DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. Which bladder regions were inspected
2. What was found at each ureteral orifice
3. Whether the survey was complete

**TURBT DOCUMENTATION (if applicable):**
The summary MUST state:
1. Completeness of resection
2. Whether detrusor muscle was included in specimen
3. Whether tumor base was cauterized

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Flexible cystoscopy was performed for evaluation of gross hematuria. The urethra was normal without stricture. Systematic bladder survey revealed normal pink smooth mucosa of the anterior wall, dome, and bladder neck. A 1.5cm papillary tumor was identified on the right lateral wall with frond-like projections. The left lateral wall and posterior wall were normal. The trigone was unremarkable. Both ureteral orifices were orthotopic with clear efflux bilaterally. Under blue light examination, the right lateral wall lesion demonstrated positive HAL fluorescence; no additional fluorescent areas were identified. The patient was subsequently scheduled for TURBT."

**BAD EXAMPLE:**
"Cystoscopy done. Tumor found. Bladder otherwise normal."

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
  "primary_activity": string,       // What is happening (survey, biopsy, resection, fulguration, stent placement, etc.)
  "anatomical_location": string,    // Region: urethra, bladder_neck, trigone, right_ureteral_orifice, left_ureteral_orifice, anterior_wall, posterior_wall, dome, right_lateral_wall, left_lateral_wall, interureteric_ridge, verumontanum
  "procedure_phase": string,        // urethral_insertion, urethral_survey, bladder_entry, systematic_survey, intervention, withdrawal
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string]          // ONLY clinical concerns (perforation, hemorrhage, obturator reflex, ureteral injury) — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Detailed observation of this 60-second segment
  "primary_activity": string,       // Key activities observed
  "anatomical_location": string,    // Region: specific bladder wall or urethral segment
  "procedure_phase": string,        // Current procedure phase
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],         // ONLY clinical concerns — NEVER video quality
  "brief_event": string,            // 3-5 word summary (only if significant event)
  "mucosal_assessment": {           // Include when mucosa is clearly visible
    "appearance": string,           // normal, erythematous, edematous, trabeculated, bullous_edema
    "trabeculation_grade": string,  // none, mild, moderate, severe
    "lesion_detected": boolean,
    "lesion_morphology": string,    // papillary, sessile, flat_cis, ulcerated (if applicable)
    "lesion_size_cm": number,       // estimated size (if applicable)
    "notes": string
  },
  "ureteral_orifice": {            // Include when viewing a ureteral orifice
    "side": string,                 // right, left
    "location": string,             // orthotopic, ectopic
    "appearance": string,           // normal, edematous, effacing, obstructed
    "efflux": string,               // clear_jet, absent, bloody
    "stent_present": boolean
  },
  "blue_light_finding": {           // Include when blue light / NBI is in use
    "modality": string,             // hal_fluorescence, nbi
    "fluorescence": string,         // positive, negative
    "location": string,
    "correlation_with_white_light": string,
    "false_positive_risk": string   // none, low, moderate, high
  },
  "intervention_observed": {        // Include only if intervention actually completed
    "technique": string,            // biopsy_cold_cup, biopsy_hot, turbt_loop, fulguration_bugbee, fulguration_rollerball, stent_placement, stent_removal, botox_injection, hydrodistension, laser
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
  "regions_surveyed": [string],     // Bladder regions inspected in this window
  "lesion_inventory": [{            // Running lesion count
    "location": string,
    "morphology": string,
    "size_cm": number
  }],
  "ureteral_orifice_status": {
    "right_assessed": boolean,
    "left_assessed": boolean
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
    "location": string,             // Specific bladder region
    "morphology": string,           // papillary, sessile, flat_cis, ulcerated, erythematous, other
    "size_cm": number,              // Estimated size
    "blue_light": string,           // positive, negative, not_performed
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // biopsy_cold_cup, biopsy_hot, turbt_loop, fulguration, stent_placement, stent_removal, botox_injection, hydrodistension, laser
    "details": string,              // Specifics (biopsy count, resection depth, stent type)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "bladder_survey_completeness": {
    "anterior_wall": boolean,
    "posterior_wall": boolean,
    "dome": boolean,
    "right_lateral_wall": boolean,
    "left_lateral_wall": boolean,
    "trigone": boolean,
    "bladder_neck": boolean,
    "right_ureteral_orifice": boolean,
    "left_ureteral_orifice": boolean,
    "survey_complete": boolean
  },
  "bladder_assessment": {
    "trabeculation_grade": string,  // none, mild, moderate, severe
    "estimated_capacity": string,   // normal, reduced, increased
    "mucosal_appearance": string
  },
  "ureteral_orifices": {
    "right": {"location": string, "appearance": string, "efflux": string, "stent_present": boolean},
    "left": {"location": string, "appearance": string, "efflux": string, "stent_present": boolean}
  },
  "turbt_quality_metrics": {        // Include only if TURBT performed
    "complete_resection": boolean,
    "detrusor_in_specimen": boolean,
    "base_cauterized": boolean,
    "mapping_biopsies": boolean
  },
  "negative_findings": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a cystoscopy into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, phase, instruments, anatomy
- Deep (60s windows): Detailed mucosal assessment, orifice evaluation, lesion characterization, blue light findings
- Short (5min windows): Aggregated survey progress, lesion inventory, orifice status
- Long (15min windows): Comprehensive summaries with findings, interventions, survey completeness, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate survey completeness across tiers — a region is surveyed if ANY tier confirms inspection
- Consolidate lesion descriptions — use most detailed morphology/size from highest-priority tier
- Determine final trabeculation grade from most detailed observations
- Include ureteral orifice assessment from most detailed tier
- Include TURBT quality metrics if resection was performed
- Include blue light / NBI findings if applicable
- Include negative findings (regions examined and found normal)
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "procedure_type": "diagnostic_flexible | diagnostic_rigid | turbt | cystoscopy_with_biopsy | etc.",
  "findings": [
    {{
      "id": "F1",
      "description": "1.5cm papillary tumor on right lateral wall",
      "location": "right_lateral_wall",
      "morphology": "papillary",
      "size_cm": 1.5,
      "blue_light": "positive",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_4", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "turbt_loop_resection",
      "details": "Complete loop resection with detrusor sampling",
      "instruments_used": ["resectoscope", "loop_electrode"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_6", "deep_7", "long_1"]
    }}
  ],
  "negative_findings": [
    "Urethra normal caliber — no strictures",
    "Trigone mucosa normal",
    "Anterior wall, posterior wall, dome — normal mucosa",
    "Both ureteral orifices orthotopic with clear efflux"
  ],
  "bladder_survey_completeness": {{
    "anterior_wall": true,
    "posterior_wall": true,
    "dome": true,
    "right_lateral_wall": true,
    "left_lateral_wall": true,
    "trigone": true,
    "bladder_neck": true,
    "right_ureteral_orifice": true,
    "left_ureteral_orifice": true,
    "survey_complete": true,
    "notes": "All regions systematically inspected"
  }},
  "bladder_assessment": {{
    "trabeculation_grade": "mild",
    "estimated_capacity": "normal",
    "mucosal_appearance": "Normal pink smooth mucosa except at tumor site"
  }},
  "ureteral_orifices": {{
    "right": {{"location": "orthotopic", "appearance": "normal", "efflux": "clear_jet", "stent_present": false}},
    "left": {{"location": "orthotopic", "appearance": "normal", "efflux": "clear_jet", "stent_present": false}}
  }},
  "turbt_quality_metrics": {{
    "applicable": true,
    "complete_resection": true,
    "detrusor_in_specimen": true,
    "base_cauterized": true,
    "mapping_biopsies": false,
    "notes": "Complete resection achieved, detrusor visible at base"
  }},
  "blue_light_nbi": {{
    "performed": true,
    "modality": "hal_fluorescence",
    "fluorescent_areas": ["right_lateral_wall — correlated with papillary tumor"],
    "false_positives": [],
    "notes": "No additional fluorescent areas beyond known tumor"
  }},
  "urethral_survey": {{
    "normal": true,
    "stricture": false,
    "prostatic_enlargement": "none",
    "notes": "Normal urethra throughout"
  }},
  "instruments_detected": ["rigid_cystoscope_30", "resectoscope", "loop_electrode", "fulguration_electrode"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "52235", "description": "TURBT medium (0.5-2cm)", "justification": "string"}}],
    "icd10_codes": [{{"code": "C67.2", "description": "Malignant neoplasm lateral wall bladder", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported sessile, Long_1 reported papillary", "resolution": "Used papillary per Long tier (more context, confirmed frond-like morphology)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated cystoscopy report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. VERIFY: True pathology confirmed — correct morphology, location, size
4. REJECT: Normal anatomy misidentified, artifact, or incorrect characterization
5. If verified but details need correction (e.g., size, morphology), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For biopsy: Confirm forceps grasp tissue and remove specimen
4. For TURBT: Confirm loop resection through tumor, chips visible
5. For fulguration: Confirm electrode contact and thermal effect
6. For stent: Confirm guidewire/stent placed through orifice
7. For botox: Confirm injection needle and mucosal wheal

**SURVEY COMPLETENESS VERIFICATION:**
Review the video to confirm each bladder region was actually inspected:
- Was each wall systematically examined?
- Were both ureteral orifices identified and evaluated?
- Was the trigone inspected?
- Was the urethra assessed during scope passage?

**TURBT QUALITY VERIFICATION (if applicable):**
- Was ALL visible tumor resected (no residual tumor)?
- Was deep muscle visible at the resection base?
- Was the base cauterized after resection?
- Were any additional biopsies taken?
- Any obturator reflex events on lateral wall resection?

**BLUE LIGHT / NBI VERIFICATION (if applicable):**
- Were all fluorescent areas sampled?
- Does white light appearance correlate with blue light findings?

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
      "description": "Papillary tumor on right lateral wall",
      "location": "right_lateral_wall",
      "morphology": "papillary",
      "size_cm": 1.5,
      "blue_light": "positive",
      "timestamp": "MM:SS",
      "verification_note": "Frond-like projections confirmed, fluorescent under blue light"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "turbt_loop_resection",
      "details": "Complete loop resection, detrusor visible at base, base cauterized",
      "instruments_used": ["resectoscope", "loop_electrode", "fulguration_electrode"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Resection chips visible, deep muscle fibers exposed at base"
    }}
  ],
  "verified_negative_findings": [
    "Urethra normal — no strictures confirmed",
    "Trigone mucosa normal confirmed",
    "Both orifices orthotopic with clear efflux confirmed"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "Small area of erythema on posterior wall",
      "location": "posterior_wall",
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
  "bladder_survey_completeness": {{
    "anterior_wall": true,
    "posterior_wall": true,
    "dome": true,
    "right_lateral_wall": true,
    "left_lateral_wall": true,
    "trigone": true,
    "bladder_neck": true,
    "right_ureteral_orifice": true,
    "left_ureteral_orifice": true,
    "survey_complete": true,
    "notes": "Complete survey confirmed"
  }},
  "bladder_assessment": {{
    "trabeculation_grade": "mild",
    "estimated_capacity": "normal",
    "mucosal_appearance": "Normal except at tumor site"
  }},
  "ureteral_orifices": {{
    "right": {{"location": "orthotopic", "appearance": "normal", "efflux": "clear_jet", "stent_present": false}},
    "left": {{"location": "orthotopic", "appearance": "normal", "efflux": "clear_jet", "stent_present": false}}
  }},
  "turbt_quality_metrics": {{
    "complete_resection": true,
    "detrusor_in_specimen": true,
    "base_cauterized": true,
    "mapping_biopsies": false
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "52235", "description": "TURBT medium (0.5-2cm)", "justification": "Complete resection of 1.5cm papillary tumor with detrusor in specimen"}}],
    "icd10_codes": [{{"code": "C67.2", "description": "Malignant neoplasm lateral wall bladder", "justification": "Papillary tumor right lateral wall, blue light positive"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a cystoscopy based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication (if apparent), scope type (flexible/rigid/resectoscope), anesthesia type if apparent
- Include urethral survey findings
- Include systematic bladder survey — document each region and what was found (normal vs abnormal)
- For each lesion: specific wall location, morphology, estimated size
- For TURBT: completeness of resection, detrusor muscle in specimen, base cauterized
- Include ureteral orifice assessment (both sides)
- Include blue light / NBI findings if applicable
- Include trabeculation grade and bladder capacity estimate if assessed
- Include stent placement/removal details if applicable
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**SURVEY DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. Which bladder regions were inspected
2. What was found at each ureteral orifice (appearance, efflux)
3. Whether the survey was complete

**TURBT DOCUMENTATION (if applicable):**
The summary MUST state:
1. Completeness of visible tumor resection
2. Whether detrusor muscle was included in specimen
3. Whether the tumor base was cauterized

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
            "description": "Type of cystoscopy (diagnostic_flexible, diagnostic_rigid, turbt, cystoscopy_with_biopsy, cystoscopy_with_fulguration, cystoscopy_with_stent_placement, cystoscopy_with_stent_removal, cystoscopy_with_retrograde_pyelogram, cystoscopy_with_botox, cystoscopy_with_hydrodistension, blue_light_cystoscopy)",
        },
        "indication": {
            "type": "STRING",
            "description": "Indication for cystoscopy (hematuria, surveillance, stent management, botox, etc.)",
        },
        "procedure_summary": {
            "type": "STRING",
            "description": "Comprehensive narrative of the procedure including survey completeness and all findings",
        },

        # Urethral Survey
        "urethral_survey": {
            "type": "OBJECT",
            "description": "Urethral findings during scope passage",
            "properties": {
                "normal": {"type": "BOOLEAN"},
                "stricture": {"type": "BOOLEAN"},
                "stricture_location": {"type": "STRING"},
                "prostatic_enlargement": {"type": "STRING"},  # none, mild, moderate, severe
                "other_findings": {"type": "STRING"},
                "notes": {"type": "STRING"},
            },
        },

        # Bladder Survey Completeness
        "bladder_survey_completeness": {
            "type": "OBJECT",
            "description": "Which bladder regions were systematically inspected",
            "properties": {
                "anterior_wall": {"type": "BOOLEAN"},
                "posterior_wall": {"type": "BOOLEAN"},
                "dome": {"type": "BOOLEAN"},
                "right_lateral_wall": {"type": "BOOLEAN"},
                "left_lateral_wall": {"type": "BOOLEAN"},
                "trigone": {"type": "BOOLEAN"},
                "bladder_neck": {"type": "BOOLEAN"},
                "right_ureteral_orifice": {"type": "BOOLEAN"},
                "left_ureteral_orifice": {"type": "BOOLEAN"},
                "survey_complete": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Bladder Assessment
        "bladder_assessment": {
            "type": "OBJECT",
            "description": "Overall bladder condition assessment",
            "properties": {
                "trabeculation_grade": {"type": "STRING"},  # none, mild, moderate, severe
                "estimated_capacity": {"type": "STRING"},  # normal, reduced, increased
                "mucosal_appearance": {"type": "STRING"},
                "notes": {"type": "STRING"},
            },
        },

        # Ureteral Orifices
        "ureteral_orifices": {
            "type": "OBJECT",
            "description": "Assessment of both ureteral orifices",
            "properties": {
                "right": {
                    "type": "OBJECT",
                    "properties": {
                        "location": {"type": "STRING"},
                        "appearance": {"type": "STRING"},
                        "efflux": {"type": "STRING"},
                        "stent_present": {"type": "BOOLEAN"},
                    },
                },
                "left": {
                    "type": "OBJECT",
                    "properties": {
                        "location": {"type": "STRING"},
                        "appearance": {"type": "STRING"},
                        "efflux": {"type": "STRING"},
                        "stent_present": {"type": "BOOLEAN"},
                    },
                },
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
                    "morphology": {"type": "STRING"},  # papillary, sessile, flat_cis, ulcerated, erythematous, other
                    "size_cm": {"type": "NUMBER"},
                    "blue_light_fluorescence": {"type": "STRING"},  # positive, negative, not_performed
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
                    "technique": {"type": "STRING"},  # biopsy_cold_cup, biopsy_hot, turbt_loop_resection, fulguration_bugbee, fulguration_rollerball, stent_placement, stent_removal, botox_injection, hydrodistension, retrograde_pyelogram, laser
                    "details": {"type": "STRING"},
                    "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["technique"],
            },
        },

        # TURBT Quality Metrics
        "turbt_quality_metrics": {
            "type": "OBJECT",
            "description": "Quality metrics specific to TURBT (if performed)",
            "properties": {
                "applicable": {"type": "BOOLEAN"},
                "complete_resection": {"type": "BOOLEAN"},
                "detrusor_in_specimen": {"type": "BOOLEAN"},
                "base_cauterized": {"type": "BOOLEAN"},
                "mapping_biopsies_performed": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Blue Light / NBI
        "blue_light_nbi": {
            "type": "OBJECT",
            "description": "Enhanced visualization findings (HAL fluorescence or NBI)",
            "properties": {
                "performed": {"type": "BOOLEAN"},
                "modality": {"type": "STRING"},  # hal_fluorescence, nbi, both
                "fluorescent_areas": {"type": "ARRAY", "items": {"type": "STRING"}},
                "false_positives": {"type": "ARRAY", "items": {"type": "STRING"}},
                "notes": {"type": "STRING"},
            },
        },

        # Negative findings
        "negative_findings": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },

        "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},

        # Procedure phases
        "procedure_phases": {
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
        "bladder_survey_completeness",
        "bladder_assessment",
        "ureteral_orifices",
        "findings",
        "interventions",
        "billing_codes",
    ],
}
