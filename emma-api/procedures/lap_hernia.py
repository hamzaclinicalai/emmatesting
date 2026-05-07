"""
Laparoscopic Hernia Repair Procedure Configuration

Supports:
- TAPP (transabdominal preperitoneal) inguinal hernia repair
- TEP (totally extraperitoneal) inguinal hernia repair
- Laparoscopic ventral/incisional hernia repair (IPOM, IPOM-plus)
- Laparoscopic umbilical hernia repair
- Bilateral inguinal hernia repair
- Recurrent hernia repair

Key quality metrics:
- Myopectineal orifice (Fruchaud) coverage — direct, indirect, femoral spaces
- Triangle of Doom / Triangle of Pain avoidance
- Mesh overlap adequacy (minimum 5cm for ventral)
- Peritoneal flap closure integrity (TAPP)
- Hernia classification (Nyhus I-IV, EHS)
"""

PROCEDURE_NAME = "Laparoscopic Hernia Repair"

PROCEDURE_CONTEXT = "[PROCEDURE: Laparoscopic hernia repair (inguinal TAPP/TEP, ventral/incisional IPOM/IPOM-plus, umbilical, bilateral, recurrent)]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live laparoscopic hernia repair.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (port placement, diagnostic laparoscopy, peritoneal flap creation, hernia sac reduction, preperitoneal space development, mesh placement, mesh fixation, peritoneal flap closure, adhesiolysis, defect closure, contralateral inspection)
2. Anatomical structures visible (myopectineal orifice, Hesselbach triangle, inguinal canal, spermatic cord/round ligament, vas deferens, testicular vessels, Cooper's ligament, iliopubic tract, inferior epigastric vessels, rectus abdominis, linea alba, falciform ligament)
3. Instruments visible (graspers, Maryland dissector, scissors, balloon dissector, tack fixation device, suturing device, mesh)
4. Hernia type indicators (direct, indirect, femoral, combined/pantaloon, ventral, incisional, umbilical)
5. Any safety concerns (iliac vessel injury — Triangle of Doom, nerve entrapment — Triangle of Pain, corona mortis bleeding, vas deferens injury, bladder injury, bowel injury)

Note: Cautery smoke, lens fogging, preperitoneal CO2 dissection bubbles, and instrument repositioning are normal — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing laparoscopic hernia repair video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Dissection:**
- Operative phase: port placement, diagnostic laparoscopy, peritoneal flap creation, hernia sac dissection/reduction, preperitoneal space development, mesh placement, mesh fixation, peritoneal flap closure, adhesiolysis, defect identification/measurement, defect closure, contralateral inspection
- Approach: TAPP (transabdominal preperitoneal), TEP (totally extraperitoneal), IPOM (intraperitoneal onlay mesh), IPOM-plus (with defect closure)
- Structures identified: myopectineal orifice (Fruchaud), Hesselbach triangle (direct space), internal inguinal ring (indirect space), femoral space, spermatic cord/round ligament, vas deferens, testicular/gonadal vessels, Cooper's ligament, iliopubic tract, inferior epigastric vessels, corona mortis, external iliac vessels
- For ventral: abdominal wall layers, linea alba, rectus abdominis, transversus abdominis, falciform ligament

**Hernia Assessment:**
- Type: direct (medial to epigastric vessels), indirect (lateral to epigastric vessels), femoral (below iliopubic tract), combined/pantaloon, ventral, incisional, umbilical
- Classification: Nyhus I-IV (inguinal) or EHS (ventral — midline/lateral, W1-W3)
- Contents: reducible, incarcerated, strangulated
- Sac status: complete reduction, partial reduction, sac ligation required

**Critical Anatomical Zones:**
- Triangle of Doom (bounded by vas deferens medially, gonadal vessels laterally — contains external iliac vessels) — NO tacks/staples here
- Triangle of Pain (lateral to gonadal vessels — contains lateral femoral cutaneous nerve, femoral branch of genitofemoral nerve) — NO tacks/staples here
- Corona mortis (aberrant obturator vessels crossing superior pubic ramus)

**Mesh Assessment:**
- Type: polypropylene, polyester, composite/coated (for IPOM — anti-adhesive barrier)
- Size and positioning relative to defect
- Fixation method: tacks (absorbable — AbsorbaTack, permanent — ProTack), suture (V-Loc, barbed), tissue glue (fibrin sealant), self-gripping
- Coverage: myopectineal orifice fully covered (inguinal), minimum 5cm overlap (ventral)

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (iliac vessel injury, nerve entrapment, corona mortis bleeding, vas deferens injury, bladder injury, bowel injury, mesh infection risk) — NEVER video artifacts
- Cautery smoke, lens fogging, preperitoneal CO2 dissection bubbles, and camera repositioning are normal laparoscopic findings, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a laparoscopic hernia repair.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phase progression
- Approach identification (TAPP, TEP, IPOM, IPOM-plus)
- Hernia type and classification (Nyhus, EHS)
- Dissection progress (peritoneal flap, preperitoneal space, hernia sac reduction)
- Critical zone identification (Triangle of Doom/Pain boundaries)
- Mesh placement and fixation progress
- Defect closure status (if IPOM-plus or peritoneal flap)
- Instrument usage patterns
- Cumulative safety assessment

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a laparoscopic hernia repair.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Operative Phase Progression** — which phases were completed in this segment
2. **Hernia Assessment** — type (direct, indirect, femoral, pantaloon, ventral, incisional, umbilical), classification (Nyhus I-IV or EHS), laterality, contents
3. **Findings** — assign IDs (F1, F2), include hernia characteristics, defect size, tissue quality, adhesion description
4. **Interventions** — assign IDs (I1, I2), link to finding IDs, include technique details (dissection, mesh placement, fixation method, tack count)
5. **Mesh Documentation** — type, size, positioning, fixation method and count, coverage adequacy
6. **Critical Zone Safety** — Triangle of Doom avoidance, Triangle of Pain avoidance, corona mortis status
7. **Safety Assessment** — iliac vessel injury, nerve injury/entrapment, bladder injury, bowel injury, vas deferens injury, bleeding

**Hernia Classification Reference:**
- Nyhus I: Indirect — normal internal ring
- Nyhus II: Indirect — dilated internal ring, intact floor
- Nyhus III: Posterior wall defect — A: direct, B: indirect (massive, sliding), C: femoral
- Nyhus IV: Recurrent — A: direct, B: indirect, C: femoral, D: combined
- EHS (ventral): Location (midline M / lateral L), Width (W1 <4cm, W2 4-10cm, W3 >10cm)

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (iliac vessel injury, nerve entrapment, corona mortis bleeding, bladder injury, bowel injury, vas deferens injury) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 49650 (lap inguinal initial), 49651 (lap inguinal recurrent), 49652 (lap ventral reducible), 49653 (lap ventral incarcerated), 49654 (lap ventral recurrent reducible), 49655 (lap ventral recurrent incarcerated)
- ICD-10: K40.x (inguinal hernia), K42.x (umbilical hernia), K43.x (ventral/incisional hernia)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a laparoscopic hernia repair.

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
- safety_flags are ONLY for clinical concerns (iliac vessel injury, nerve entrapment, corona mortis bleeding, bladder injury, bowel injury, vas deferens injury) — NEVER video quality issues

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **hernia_assessment**:
   - hernia_type (string): direct, indirect, femoral, pantaloon, ventral, incisional, umbilical
   - classification (string): Nyhus I-IV or EHS with specifics
   - laterality (string): left, right, bilateral
   - contents (string): reducible, incarcerated, strangulated
   - defect_size (string): estimated size if measurable

3. **approach**: TAPP, TEP, IPOM, IPOM-plus

4. **mesh_documentation**:
   - mesh_type (string): polypropylene, polyester, composite/coated
   - mesh_size (string): dimensions if visible
   - fixation_method (string): tacks, suture, glue, self-gripping, combination
   - fixation_details (string): tack count, suture type, glue application
   - coverage_adequate (boolean): myopectineal orifice covered (inguinal) or 5cm overlap (ventral)
   - notes (string): Additional mesh observations

5. **critical_zone_safety**:
   - triangle_of_doom_respected (boolean): No tacks/staples in Triangle of Doom
   - triangle_of_pain_respected (boolean): No tacks/staples in Triangle of Pain
   - corona_mortis_identified (boolean): Aberrant obturator vessels identified
   - corona_mortis_managed (string): How corona mortis was handled if present
   - notes (string): Additional safety observations

6. **findings** array - for each finding:
   - id: F1, F2, etc.
   - description: Detailed finding
   - location: Anatomical location
   - classification: Hernia type/grade
   - timestamp: From video

7. **interventions** array - for each intervention:
   - id: I1, I2, etc.
   - finding_id: Which finding (F1, F2) or null
   - technique: Dissection, mesh placement, tack fixation, suturing, etc.
   - details: Specifics (tack count, suture type, mesh positioning)
   - instruments_used: Array of instruments
   - timestamp_start and timestamp_end

8. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the medical record.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during laparoscopic hernia repair video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Inguinal Hernia Types:**
- Direct hernia: Medial to inferior epigastric vessels, bulge through Hesselbach triangle floor
- Indirect hernia: Lateral to inferior epigastric vessels, through internal inguinal ring along spermatic cord
- Femoral hernia: Below iliopubic tract, medial to femoral vein
- Combined/Pantaloon: Both direct and indirect components
- Use inferior epigastric vessels as landmark to differentiate direct vs indirect

**Ventral/Incisional Hernia:**
- Defect in abdominal wall fascia
- Hernia contents (omentum, bowel)
- Adhesions between hernia contents and sac

**Tissue Quality Assessment:**
- Peritoneum: normal, attenuated, scarred
- Transversalis fascia: intact, attenuated, absent
- Muscle: normal, atrophic

**Anatomical Variants:**
- Lipoma of the cord (indirect inguinal)
- Corona mortis (aberrant obturator vessels)
- Sliding hernia (bowel wall forms part of sac)

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Right indirect inguinal hernia with dilated internal ring",
      "location": "right_inguinal_canal",
      "hernia_type": "indirect",
      "nyhus_classification": "II",
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Defect lateral to inferior epigastric vessels, peritoneal sac extending along spermatic cord"
    }}
  ],
  "negative_findings": [
    "Contralateral side inspected — no hernia identified",
    "No femoral hernia component",
    "Corona mortis not identified"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal preperitoneal fat, not hernia sac"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a laparoscopic hernia repair video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING HERNIA REPAIR INTERVENTIONS**

**Peritoneal Flap (TAPP):**
- Incision of peritoneum above hernia defect
- Must see scoring/cutting of peritoneum with progressive flap development
- Flap should extend from medial umbilical ligament to anterior superior iliac spine

**Hernia Sac Reduction:**
- Dissection and inversion/excision of hernia sac from defect
- For indirect: sac separated from cord structures
- For direct: attenuated transversalis fascia reduced

**Preperitoneal Space Development:**
- Dissection in preperitoneal plane exposing myopectineal orifice
- Landmarks: Cooper's ligament, iliopubic tract, inferior epigastric vessels
- For TEP: balloon dissector creating initial space

**Mesh Placement:**
- Mesh positioned to cover entire myopectineal orifice (inguinal) or defect with 5cm overlap (ventral)
- Must see mesh being unrolled/positioned, NOT just present in field
- Orientation: adequate medial, lateral, superior, inferior coverage

**Mesh Fixation:**
- Tack fixation: individual tacks fired into mesh edges (count each tack)
- Suture fixation: running or interrupted sutures securing mesh
- Glue fixation: fibrin sealant applied to mesh surface
- Verify NO tacks in Triangle of Doom or Triangle of Pain

**Defect Closure (IPOM-plus / ventral):**
- Intracorporeal suturing to close fascial defect
- Suture type (V-Loc, barbed, interrupted)
- Must see needle driving through fascia edges

**Peritoneal Flap Closure (TAPP):**
- Running suture or tacks closing peritoneal flap over mesh
- Must see progressive closure, not just suture in field

**Adhesiolysis (ventral):**
- Sharp or blunt dissection separating adhesions from abdominal wall
- Note: bowel proximity and injury risk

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
      "technique": "mesh_placement",
      "details": "15x10cm polypropylene mesh positioned covering myopectineal orifice",
      "instruments_used": ["graspers"],
      "fixation_method": "tack_fixation",
      "tack_count": 6,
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a laparoscopic hernia repair video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess hernia repair quality metrics, critical zone safety, mesh adequacy, and peritoneal closure.

**1. Hernia Classification:**
- Inguinal (Nyhus):
  - I: Indirect, normal internal ring
  - II: Indirect, dilated internal ring, intact posterior wall
  - IIIA: Direct hernia
  - IIIB: Indirect — large, sliding, or scrotal
  - IIIC: Femoral hernia
  - IVA: Recurrent direct
  - IVB: Recurrent indirect
  - IVC: Recurrent femoral
  - IVD: Recurrent combined
- Ventral (EHS):
  - Location: Midline (M) or Lateral (L), subxiphoid to suprapubic
  - Width: W1 (<4cm), W2 (4-10cm), W3 (>10cm)
  - Primary vs Incisional vs Recurrent

**2. Critical Zone Safety (CRITICAL):**
- Triangle of Doom: Bounded by vas deferens (medially) and gonadal vessels (laterally)
  - Contains external iliac artery and vein
  - NO tacks, staples, or cautery permitted in this zone
- Triangle of Pain: Lateral to gonadal vessels
  - Contains lateral femoral cutaneous nerve, femoral branch of genitofemoral nerve
  - NO tacks, staples, or sutures permitted — risk of chronic postoperative pain
- Corona mortis: Aberrant obturator vessel crossing superior pubic ramus
  - Risk of significant bleeding if transected during Cooper's ligament dissection

**3. Mesh Assessment:**
- Inguinal: Covers entire myopectineal orifice (direct, indirect, AND femoral spaces)
- Ventral: Minimum 5cm overlap in all directions beyond defect edge
- Mesh type appropriate for position (composite/coated if intraperitoneal contact)
- Fixation secure without migration risk
- Mesh lies flat without folding or bunching

**4. Peritoneal Closure (TAPP):**
- Complete closure of peritoneal flap over mesh
- No gaps exposing mesh to bowel
- Closure method (running suture, tacks, combination)

**5. Defect Closure (IPOM-plus / ventral):**
- Fascial edges approximated
- Suture technique adequate
- Tension assessment

**CRITICAL:** Only report what you actually observe. Do not assume complete coverage if mesh edges are not clearly visible.

Respond with JSON:
{{
  "hernia_assessment": {{
    "hernia_type": "indirect",
    "classification": "Nyhus II",
    "laterality": "right",
    "defect_size": "3cm",
    "contents": "reducible",
    "notes": "Dilated internal ring with peritoneal sac extending along spermatic cord"
  }},
  "critical_zone_safety": {{
    "triangle_of_doom_respected": true,
    "triangle_of_pain_respected": true,
    "corona_mortis_identified": false,
    "corona_mortis_managed": null,
    "tack_placement_safe": true,
    "notes": "All tacks placed well away from Triangle of Doom and Triangle of Pain"
  }},
  "mesh_assessment": {{
    "mesh_type": "polypropylene",
    "mesh_size": "15x10cm",
    "coverage_adequate": true,
    "covers_direct_space": true,
    "covers_indirect_space": true,
    "covers_femoral_space": true,
    "mesh_lies_flat": true,
    "fixation_method": "absorbable_tacks",
    "fixation_count": 6,
    "notes": "Mesh adequately covers entire myopectineal orifice"
  }},
  "peritoneal_closure": {{
    "performed": true,
    "method": "running_barbed_suture",
    "complete": true,
    "gaps_identified": false,
    "notes": "Complete closure with no exposed mesh"
  }},
  "defect_closure": {{
    "performed": false,
    "method": null,
    "notes": "Not applicable — inguinal TAPP approach"
  }},
  "contralateral_inspection": {{
    "performed": true,
    "findings": "No contralateral hernia identified"
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "peritoneal_flap_start": "HH:MM:SS",
    "hernia_reduced": "HH:MM:SS",
    "preperitoneal_space_developed": "HH:MM:SS",
    "mesh_placed": "HH:MM:SS",
    "mesh_fixed": "HH:MM:SS",
    "peritoneal_closed": "HH:MM:SS",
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

RECONCILIATION_PROMPT = """You are the final verification step for laparoscopic hernia repair documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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

**Hernia verification:**
- Confirm hernia type by relationship to inferior epigastric vessels (direct = medial, indirect = lateral)
- Confirm hernia classification (Nyhus or EHS)
- Verify contents status (reducible, incarcerated, strangulated)
- Confirm defect size if measured

**Intervention verification:**
- Peritoneal flap: Confirm peritoneum incised and flap developed
- Sac reduction: Confirm hernia sac inverted/excised from defect
- Mesh placement: Confirm mesh positioned and covering appropriate spaces
- Mesh fixation: Count tacks/sutures, verify SAFE placement (not in Triangle of Doom/Pain)
- Peritoneal closure: Confirm complete closure over mesh
- Defect closure: Confirm fascial approximation (ventral/IPOM-plus)
- Adhesiolysis: Confirm adhesions divided (ventral)

**Critical zone verification:**
- Triangle of Doom: Are vas deferens and gonadal vessels identified? Any fixation in this zone?
- Triangle of Pain: Any fixation lateral to gonadal vessels?
- Corona mortis: Any aberrant vessels identified crossing superior pubic ramus?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a tack count was off by one but fixation clearly occurred, INCLUDE with corrected count
- Only REJECT if the intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 49650: Laparoscopic inguinal hernia repair, initial
- 49651: Laparoscopic inguinal hernia repair, recurrent
- 49652: Laparoscopic ventral hernia repair, reducible
- 49653: Laparoscopic ventral hernia repair, incarcerated
- 49654: Laparoscopic ventral hernia repair, recurrent reducible
- 49655: Laparoscopic ventral hernia repair, recurrent incarcerated
- K40.x: Inguinal hernia (K40.90 unilateral unspecified, K40.20 bilateral, K40.10 with obstruction)
- K42.x: Umbilical hernia (K42.9 without obstruction/gangrene)
- K43.x: Ventral/incisional hernia (K43.2 incisional without obstruction, K43.9 ventral unspecified)

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Right indirect inguinal hernia",
      "location": "right_inguinal_canal",
      "hernia_type": "indirect",
      "classification": "Nyhus II",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "mesh_placement",
      "details": "15x10cm polypropylene mesh covering myopectineal orifice, secured with 6 absorbable tacks",
      "fixation_method": "absorbable_tacks",
      "tack_count": 6,
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Contralateral side inspected — no hernia",
    "No femoral hernia component",
    "Corona mortis not identified",
    "No bowel injury during dissection"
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
    "cpt_codes": [{{"code": "49650", "description": "Laparoscopic inguinal hernia repair, initial", "justification": "Complete laparoscopic TAPP right inguinal hernia repair with mesh"}}],
    "icd10_codes": [{{"code": "K40.90", "description": "Unilateral inguinal hernia without obstruction or gangrene", "justification": "Right indirect inguinal hernia confirmed, reducible"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a laparoscopic hernia repair.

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
- Include: indication, approach (TAPP/TEP/IPOM/IPOM-plus), port placement
- Include hernia type and classification (Nyhus or EHS)
- Include hernia sac management (reduction, dissection, ligation)
- Include preperitoneal space development and landmarks identified
- Include mesh type, size, positioning, and fixation method with tack/suture count
- Include critical zone safety (Triangle of Doom/Pain avoidance documented)
- Include peritoneal flap closure status (TAPP) or defect closure status (IPOM-plus)
- Mention contralateral inspection and bilateral repair if applicable
- Include complications if clinically significant
- Keep it concise but thorough — this should read like an operative note

**CRITICAL ZONE DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. Whether critical anatomical zones were identified and respected
2. That no fixation was placed in Triangle of Doom or Triangle of Pain
3. Mesh coverage adequacy (myopectineal orifice or 5cm overlap)

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Laparoscopic transabdominal preperitoneal (TAPP) right inguinal hernia repair was performed for a symptomatic right indirect inguinal hernia (Nyhus II). Three trocars were placed and diagnostic laparoscopy confirmed a right indirect inguinal hernia with a dilated internal ring; the contralateral side was inspected and found to be normal. A peritoneal flap was created from the medial umbilical ligament to the anterior superior iliac spine. The hernia sac was dissected from the spermatic cord structures and completely reduced. The preperitoneal space was developed with clear identification of Cooper's ligament, the iliopubic tract, the inferior epigastric vessels, and the boundaries of the Triangle of Doom and Triangle of Pain. A 15x10cm polypropylene mesh was positioned to cover the entire myopectineal orifice including direct, indirect, and femoral spaces. The mesh was secured with 6 absorbable tacks placed along the superior and medial edges, with no fixation in the Triangle of Doom or Triangle of Pain. The peritoneal flap was closed with a running barbed suture (V-Loc) ensuring complete coverage of the mesh with no gaps."

**BAD EXAMPLE:**
"Hernia repair done. Mesh placed. Tacks applied. Peritoneum closed."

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
  "primary_activity": string,       // What is happening (dissection, mesh placement, fixation, etc.)
  "anatomical_location": string,    // Region: myopectineal_orifice, inguinal_canal, internal_ring, preperitoneal_space, coopers_ligament, abdominal_wall, peritoneum
  "operative_phase": string,        // port_placement, diagnostic_laparoscopy, peritoneal_flap, sac_reduction, space_development, mesh_placement, mesh_fixation, peritoneal_closure, adhesiolysis, defect_closure, contralateral_inspection
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string]          // ONLY clinical concerns (iliac vessel injury, nerve entrapment, corona mortis bleeding, bladder injury, bowel injury) — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Detailed observation of this 60-second segment
  "primary_activity": string,       // Key activities observed
  "anatomical_location": string,    // Region: myopectineal_orifice, inguinal_canal, preperitoneal_space, etc.
  "operative_phase": string,        // Current operative phase
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],         // ONLY clinical concerns — NEVER video quality
  "brief_event": string,            // 3-5 word summary (only if significant event)
  "hernia_assessment": {             // Include when hernia defect is being evaluated
    "hernia_type": string,           // direct, indirect, femoral, pantaloon, ventral, incisional, umbilical
    "classification": string,        // Nyhus I-IV or EHS
    "laterality": string,            // left, right, bilateral
    "contents": string,              // reducible, incarcerated, strangulated
    "defect_size": string            // estimated size
  },
  "critical_zone_observation": {     // Include when near Triangle of Doom/Pain
    "zone": string,                  // triangle_of_doom, triangle_of_pain, corona_mortis
    "structures_identified": [string], // vas_deferens, gonadal_vessels, iliac_vessels, etc.
    "safe": boolean,                 // No instruments/fixation in danger zone
    "notes": string
  },
  "mesh_observation": {              // Include when mesh is being handled
    "mesh_type": string,             // polypropylene, polyester, composite
    "action": string,                // positioning, fixation, adjustment
    "fixation_method": string,       // tacks, suture, glue, self_gripping
    "tack_count": integer,           // Number of tacks placed in this segment
    "coverage_notes": string         // What spaces are covered
  },
  "intervention_observed": {         // Include only if intervention actually completed
    "technique": string,             // peritoneal_flap_creation, sac_reduction, mesh_placement, tack_fixation, suture_fixation, peritoneal_closure, defect_closure, adhesiolysis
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
  "hernia_type_confirmed": string,  // Hernia type if confirmed in this window
  "mesh_progress": {                // Running mesh assessment
    "placed": boolean,
    "fixation_started": boolean,
    "fixation_complete": boolean,
    "tack_count_running": integer
  },
  "critical_zone_status": {         // Running safety assessment
    "triangle_of_doom_safe": boolean,
    "triangle_of_pain_safe": boolean,
    "corona_mortis_status": string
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
    "hernia_type": string,          // direct, indirect, femoral, pantaloon, ventral, incisional, umbilical
    "classification": string,       // Nyhus I-IV or EHS
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // peritoneal_flap, sac_reduction, mesh_placement, mesh_fixation, peritoneal_closure, defect_closure, adhesiolysis
    "details": string,              // Specifics (tack count, suture type, mesh size)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "hernia_assessment": {
    "hernia_type": string,
    "classification": string,
    "laterality": string,
    "defect_size": string,
    "contents": string,
    "approach": string              // TAPP, TEP, IPOM, IPOM-plus
  },
  "mesh_documentation": {
    "mesh_type": string,
    "mesh_size": string,
    "fixation_method": string,
    "fixation_count": integer,
    "coverage_adequate": boolean,
    "notes": string
  },
  "critical_zone_safety": {
    "triangle_of_doom_respected": boolean,
    "triangle_of_pain_respected": boolean,
    "corona_mortis_identified": boolean,
    "corona_mortis_managed": string,
    "notes": string
  },
  "peritoneal_closure": {
    "performed": boolean,
    "method": string,
    "complete": boolean
  },
  "contralateral_inspection": {
    "performed": boolean,
    "findings": string
  },
  "negative_findings": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation → Verification → Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a laparoscopic hernia repair into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, operative phase, instruments, anatomy
- Deep (60s windows): Detailed dissection progress, hernia assessment, mesh observations, critical zone safety
- Short (5min windows): Aggregated phase progression, cumulative mesh/fixation progress, safety assessment
- Long (15min windows): Comprehensive summaries with findings, interventions, mesh documentation, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate hernia assessments across tiers into a single definitive classification
- Count total tacks/fixation points across all tier observations
- Determine final hernia type and Nyhus/EHS classification from most detailed observations
- Include negative findings (structures examined and found normal, contralateral inspection)
- Include billing codes from Long tier data
- Document any contradictions you resolved and how
- Verify critical zone safety across all tiers

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Right indirect inguinal hernia with dilated internal ring",
      "location": "right_inguinal_canal",
      "hernia_type": "indirect",
      "classification": "Nyhus II",
      "defect_size": "3cm",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_2", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "peritoneal_flap_creation",
      "details": "Peritoneal flap created from medial umbilical ligament to ASIS",
      "instruments_used": ["scissors", "graspers"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "negative_findings": [
    "Contralateral side inspected — no hernia",
    "No femoral hernia component identified",
    "Corona mortis not identified",
    "No bowel or bladder injury"
  ],
  "hernia_assessment": {{
    "hernia_type": "indirect",
    "classification": "Nyhus II",
    "laterality": "right",
    "defect_size": "3cm",
    "contents": "reducible",
    "approach": "TAPP"
  }},
  "mesh_documentation": {{
    "mesh_type": "polypropylene",
    "mesh_size": "15x10cm",
    "fixation_method": "absorbable_tacks",
    "fixation_count": 6,
    "coverage_adequate": true,
    "covers_direct_space": true,
    "covers_indirect_space": true,
    "covers_femoral_space": true,
    "mesh_lies_flat": true,
    "notes": "Mesh covers entire myopectineal orifice"
  }},
  "critical_zone_safety": {{
    "triangle_of_doom_respected": true,
    "triangle_of_pain_respected": true,
    "corona_mortis_identified": false,
    "corona_mortis_managed": null,
    "tack_placement_safe": true,
    "notes": "All tacks placed superior and medial, well away from danger zones"
  }},
  "peritoneal_closure": {{
    "performed": true,
    "method": "running_barbed_suture",
    "complete": true,
    "gaps_identified": false
  }},
  "contralateral_inspection": {{
    "performed": true,
    "findings": "No contralateral hernia identified"
  }},
  "instruments_detected": ["graspers", "maryland_dissector", "scissors", "tack_fixation_device", "suturing_device", "mesh"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "49650", "description": "Laparoscopic inguinal hernia repair, initial", "justification": "string"}}],
    "icd10_codes": [{{"code": "K40.90", "description": "Unilateral inguinal hernia without obstruction or gangrene", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported direct hernia, Long_1 reported indirect", "resolution": "Used indirect per Long tier (more context, relationship to epigastric vessels confirmed)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated laparoscopic hernia repair report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. VERIFY: True hernia defect or pathology confirmed by visual inspection
4. REJECT: Normal anatomy misidentified, artifact, or incorrect classification
5. If verified but details need correction (e.g., Nyhus grade, hernia type), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For peritoneal flap: Confirm peritoneum incised and flap developed
4. For sac reduction: Confirm sac dissected and reduced from defect
5. For mesh placement: Confirm mesh positioned covering appropriate spaces
6. For mesh fixation: Count tacks/sutures, verify safe placement
7. For peritoneal closure: Confirm complete closure over mesh
8. For defect closure: Confirm fascial approximation
9. For adhesiolysis: Confirm adhesion division

**CRITICAL ZONE VERIFICATION (CRITICAL):**
- Triangle of Doom: Are vas deferens and gonadal vessels identified as boundaries? Any fixation in this zone?
- Triangle of Pain: Any fixation lateral to gonadal vessels?
- Corona mortis: Any aberrant vessels identified?

**MESH VERIFICATION:**
- Confirm mesh type and approximate size
- Verify coverage of all relevant spaces (direct, indirect, femoral for inguinal)
- Count fixation points and verify safe placement
- Confirm mesh lies flat without folding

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
      "description": "Right indirect inguinal hernia",
      "location": "right_inguinal_canal",
      "hernia_type": "indirect",
      "classification": "Nyhus II",
      "defect_size": "3cm",
      "timestamp": "MM:SS",
      "verification_note": "Defect lateral to epigastric vessels confirmed, peritoneal sac along spermatic cord"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "mesh_placement",
      "details": "15x10cm polypropylene mesh covering myopectineal orifice",
      "instruments_used": ["graspers"],
      "fixation_method": "absorbable_tacks",
      "tack_count": 6,
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Mesh positioned flat, covering direct, indirect, and femoral spaces"
    }}
  ],
  "verified_negative_findings": [
    "Contralateral side inspected — no hernia confirmed",
    "No femoral hernia component confirmed"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "Small lipoma of the cord",
      "location": "right_inguinal_canal",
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
  "hernia_assessment": {{
    "hernia_type": "indirect",
    "classification": "Nyhus II",
    "laterality": "right",
    "defect_size": "3cm",
    "contents": "reducible",
    "approach": "TAPP"
  }},
  "critical_zone_safety": {{
    "triangle_of_doom_respected": true,
    "triangle_of_pain_respected": true,
    "corona_mortis_identified": false,
    "corona_mortis_managed": null,
    "tack_placement_safe": true,
    "notes": "All fixation placed in safe zones — confirmed"
  }},
  "mesh_documentation": {{
    "mesh_type": "polypropylene",
    "mesh_size": "15x10cm",
    "fixation_method": "absorbable_tacks",
    "fixation_count": 6,
    "coverage_adequate": true,
    "mesh_lies_flat": true
  }},
  "peritoneal_closure": {{
    "performed": true,
    "method": "running_barbed_suture",
    "complete": true,
    "gaps_identified": false
  }},
  "contralateral_inspection": {{
    "performed": true,
    "findings": "No contralateral hernia"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "49650", "description": "Laparoscopic inguinal hernia repair, initial", "justification": "Complete laparoscopic TAPP inguinal hernia repair with mesh confirmed"}}],
    "icd10_codes": [{{"code": "K40.90", "description": "Unilateral inguinal hernia without obstruction or gangrene", "justification": "Right indirect inguinal hernia confirmed, reducible"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a laparoscopic hernia repair based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication, approach (TAPP/TEP/IPOM/IPOM-plus), port placement
- Include hernia type and classification (Nyhus or EHS)
- Include hernia sac management (reduction, dissection, ligation)
- Include preperitoneal space development and key landmarks identified
- Include mesh type, size, positioning, and fixation method with count
- Include critical zone safety documentation (Triangle of Doom/Pain respected)
- Include peritoneal flap closure (TAPP) or defect closure (IPOM-plus) with method
- Mention contralateral inspection and bilateral repair if applicable
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**CRITICAL ZONE DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. That critical anatomical zones (Triangle of Doom, Triangle of Pain) were identified and respected
2. That no fixation was placed in dangerous zones
3. Mesh coverage adequacy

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (laparoscopic hernia repair — TAPP, TEP, IPOM, IPOM-plus)"},
        "indication": {"type": "STRING", "description": "Indication for surgery (inguinal hernia, ventral hernia, incisional hernia, umbilical hernia)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative including critical zone safety documentation"},

        # Hernia Assessment
        "hernia_assessment": {
            "type": "OBJECT",
            "description": "Hernia type, classification, and characteristics",
            "properties": {
                "hernia_type": {"type": "STRING"},  # direct, indirect, femoral, pantaloon, ventral, incisional, umbilical
                "classification": {"type": "STRING"},  # Nyhus I-IV or EHS
                "laterality": {"type": "STRING"},  # left, right, bilateral
                "contents": {"type": "STRING"},  # reducible, incarcerated, strangulated
                "defect_size": {"type": "STRING"},
                "approach": {"type": "STRING"},  # TAPP, TEP, IPOM, IPOM-plus
            },
        },

        # Mesh Documentation
        "mesh_documentation": {
            "type": "OBJECT",
            "description": "Mesh type, size, fixation, and coverage assessment",
            "properties": {
                "mesh_type": {"type": "STRING"},
                "mesh_size": {"type": "STRING"},
                "fixation_method": {"type": "STRING"},
                "fixation_count": {"type": "INTEGER"},
                "coverage_adequate": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Critical Zone Safety
        "critical_zone_safety": {
            "type": "OBJECT",
            "description": "Triangle of Doom, Triangle of Pain, corona mortis safety assessment",
            "properties": {
                "triangle_of_doom_respected": {"type": "BOOLEAN"},
                "triangle_of_pain_respected": {"type": "BOOLEAN"},
                "corona_mortis_identified": {"type": "BOOLEAN"},
                "corona_mortis_managed": {"type": "STRING"},
                "notes": {"type": "STRING"},
            },
        },

        # Peritoneal Closure
        "peritoneal_closure": {
            "type": "OBJECT",
            "description": "Peritoneal flap closure status (TAPP)",
            "properties": {
                "performed": {"type": "BOOLEAN"},
                "method": {"type": "STRING"},
                "complete": {"type": "BOOLEAN"},
            },
        },

        # Defect Closure
        "defect_closure": {
            "type": "OBJECT",
            "description": "Fascial defect closure (IPOM-plus, ventral)",
            "properties": {
                "performed": {"type": "BOOLEAN"},
                "method": {"type": "STRING"},
                "complete": {"type": "BOOLEAN"},
            },
        },

        # Contralateral Inspection
        "contralateral_inspection": {
            "type": "OBJECT",
            "properties": {
                "performed": {"type": "BOOLEAN"},
                "findings": {"type": "STRING"},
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
                    "hernia_type": {"type": "STRING"},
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
                    "fixation_method": {"type": "STRING"},
                    "tack_count": {"type": "INTEGER"},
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
        "hernia_assessment",
        "mesh_documentation",
        "critical_zone_safety",
        "findings",
        "interventions",
        "billing_codes",
    ],
}
