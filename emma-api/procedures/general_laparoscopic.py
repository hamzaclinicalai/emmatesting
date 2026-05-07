"""
General Laparoscopic Surgery Procedure Configuration

Supports: ANY laparoscopic abdominal/pelvic surgery — cholecystectomy, appendectomy,
hernia repair, colectomy, Nissen fundoplication, bariatric procedures, adrenalectomy,
splenectomy, diagnostic laparoscopy, etc.

This is a broad "catch-all" schema that is FOU-aware (laparoscopic anatomy, port placement,
insufflation, common instruments, energy devices) but NOT procedure-specific. It does not
include CVS criteria, Parkland grading, or any procedure-specific scoring systems.

Enhanced with:
- Multi-pass synthesis and reconciliation pipeline
- Operative phase tracking (port placement through closure)
- Conversion to open assessment
- Generic pathology and intervention documentation
- Broad laparoscopic instrument and energy device awareness
"""

PROCEDURE_NAME = "Laparoscopic Surgery (General)"

PROCEDURE_CONTEXT = "[PROCEDURE: Laparoscopic surgery]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live laparoscopic surgical procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (port placement, insufflation, initial survey, exposure/retraction, dissection, main operative step, hemostasis, specimen extraction, desufflation, closure)
2. Anatomical structures visible (abdominal wall, omentum, bowel, mesentery, liver, spleen, stomach, gallbladder, appendix, colon, peritoneum, retroperitoneal structures, pelvic organs, diaphragm)
3. Instruments visible (graspers, dissectors, clip appliers, staplers, scissors, suction-irrigator, specimen bag, energy devices, needle driver, trocar)
4. Tissue handling quality (retraction, exposure, tension, countertraction)
5. Any safety concerns (bleeding, thermal injury, bowel injury, vascular injury, organ injury)

Note: Cautery smoke, lens fogging, and instrument repositioning are normal — not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing laparoscopic surgical video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Operative Field:**
- Operative phase: port placement, initial survey, exposure, dissection, main operative step, hemostasis, specimen extraction, closure
- Anatomical region: upper abdomen, lower abdomen, pelvis, retroperitoneum, abdominal wall
- Structures identified: omentum, bowel (small bowel, colon, appendix), mesentery, liver, spleen, stomach, gallbladder, peritoneum, adhesions, blood vessels, lymph nodes, nerves, ureters, bladder
- Tissue planes: peritoneal, mesenteric, retroperitoneal, fascial

**Port Placement & Access:**
- Number and position of ports (if visible)
- Trocar type (optical, bladed, bladeless)
- Insufflation status (pneumoperitoneum adequacy)
- Veress needle or Hasson technique if visible

**Tissue Handling & Dissection:**
- Dissection technique: sharp, blunt, electrosurgical, ultrasonic, combination
- Retraction quality: adequate exposure, inadequate, tissue at risk
- Tissue plane identification: correct plane, incorrect plane, unclear
- Energy device usage: monopolar cautery, bipolar, ultrasonic (Harmonic), vessel sealing (LigaSure/Enseal), argon beam

**Pathology Observed:**
- Inflammation: none, mild, moderate, severe (edema, hyperemia, friability, necrosis)
- Adhesions: none, filmy/avascular, dense/vascular, frozen
- Masses or lesions: size, location, characteristics (solid, cystic, necrotic)
- Fluid collections: serous, purulent, bilious, hemorrhagic
- Tissue abnormalities: thickening, discoloration, necrosis, perforation, ischemia

**Interventions Observed:**
- Clipping (structure, clip count, device)
- Stapling (structure, stapler type, cartridge color if visible)
- Division/transection (structure, method)
- Suturing (technique — intracorporeal, extracorporeal, running, interrupted)
- Hemostasis (method — cautery, clips, suture, pressure, hemostatic agent)
- Specimen retrieval (bag type, extraction site)

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (bleeding, thermal injury, bowel injury, vascular injury, ureteral injury, organ laceration) — NEVER video artifacts
- Cautery smoke, lens fogging, and camera repositioning are normal laparoscopic findings, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a laparoscopic surgical procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phase progression over this segment
- Anatomical region and structures worked on
- Dissection progress and tissue planes developed
- Instruments and energy devices used
- Interventions completed (clipping, stapling, division, suturing, hemostasis)
- Pathology encountered (adhesions, inflammation, masses, fluid collections)
- Cumulative safety assessment
- Conversion to open assessment (any indications suggesting need for conversion)

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a laparoscopic surgical procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Operative Phase Progression** — which phases were completed in this segment (port placement, initial survey, exposure, dissection, main operative step, hemostasis, specimen extraction, closure)
2. **Findings** — assign IDs (F1, F2), include pathology description, location, severity, characteristics
3. **Interventions** — assign IDs (I1, I2), link to finding IDs, include technique details, instruments, and device specifics
4. **Tissue Handling Assessment** — dissection quality, plane identification, retraction adequacy, energy device use
5. **Port Placement** — number, configuration, any complications (bleeding, organ injury)
6. **Safety Assessment** — bleeding events, thermal injury risk, inadvertent organ injury, conversion indicators

**Pathology Categories:**
- Adhesions: filmy/avascular, dense/vascular, frozen (grade severity)
- Inflammation: mild edema, moderate inflammation, severe/gangrenous, perforation
- Masses: solid, cystic, necrotic (size, location, relationship to adjacent structures)
- Fluid: serous, purulent, bilious, hemorrhagic (volume estimate)
- Tissue changes: ischemia, necrosis, fibrosis, edema

**Conversion to Open Assessment:**
- Was conversion to open surgery performed or considered?
- Indications: dense adhesions, unclear anatomy, bleeding, injury, inability to progress
- If subtotal/bailout procedure performed, document

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (bleeding, thermal injury, bowel injury, vascular injury, ureteral injury) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- Generate ICD-10 and CPT codes only for procedures with sufficient documentary support
- Use appropriate laparoscopic CPT codes (diagnostic 49320; surgical codes by procedure type 43280-43289, 44180-44238, 44970, 47562-47564, 49505-49659, etc.)
- Each code's justification should cite specific observations
- Prefer conservative coding when evidence for procedure completion is ambiguous"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive laparoscopic surgery procedure summary.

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

1. **Procedure type** — identify the specific laparoscopic procedure(s) performed (e.g., laparoscopic appendectomy, laparoscopic colectomy, diagnostic laparoscopy, hernia repair)
2. **Anatomical region** — abdominal quadrant(s), pelvic structures, retroperitoneum
3. **Port placement** — number and configuration of ports, access technique
4. **Operative phases** — progression from access through closure
5. **All significant findings** with locations and characteristics:
   - Adhesions (severity, location, vascularity)
   - Inflammation (severity, extent, tissue quality)
   - Masses or lesions (size, location, characteristics)
   - Fluid collections (type, volume estimate)
   - Normal anatomy confirmed
6. **All interventions** — dissection, clipping, stapling, division, suturing, hemostasis, specimen extraction
7. **All instruments and energy devices** used
8. **Conversion to open** — whether performed, considered, or not indicated
9. **Specimen extraction** — method, site, integrity
10. **Complications** — if any clinically significant events occurred
11. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- Code procedures that were performed and documented
- Use appropriate laparoscopic CPT codes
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
  "primary_activity": string,         // What is happening (dissection, retraction, clipping, etc.)
  "anatomical_location": string,      // Region: upper_abdomen, lower_abdomen, pelvis, abdominal_wall, retroperitoneum
  "operative_phase": string,          // port_placement, initial_survey, exposure, dissection, main_operative_step, hemostasis, extraction, closure
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string]            // ONLY clinical concerns — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Region and specific structures
  "operative_phase": string,          // Current operative phase
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER video quality
  "brief_event": string,              // 3-5 word summary (only if significant event)
  "dissection_detail": {              // Include when active dissection is occurring
    "technique": string,              // sharp, blunt, electrosurgical, ultrasonic, combination
    "tissue_plane": string,           // peritoneal, mesenteric, retroperitoneal, fascial, subcutaneous
    "energy_device": string,          // monopolar, bipolar, harmonic, ligasure, enseal, none
    "retraction_quality": string      // adequate, inadequate, at_risk
  },
  "pathology_observed": {             // Include only if pathology seen
    "type": string,                   // adhesions, inflammation, mass, fluid_collection, tissue_abnormality
    "severity": string,               // mild, moderate, severe
    "description": string,            // Detailed description
    "location": string                // Specific anatomical location
  },
  "intervention_observed": {          // Include only if intervention actually completed
    "type": string,                   // clipping, stapling, division, suturing, hemostasis, extraction
    "technique": string,              // Technique specifics
    "structure": string,              // What structure was acted upon
    "details": string,                // Clip count, stapler type, suture technique, etc.
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  },
  "port_placement": {                 // Include if port placement is occurring
    "port_number": integer,           // Which port (1st, 2nd, etc.)
    "location": string,               // Anatomical position (umbilical, suprapubic, LUQ, RUQ, etc.)
    "technique": string               // optical, hasson, veress, direct
  },
  "conversion_indicators": string     // Any signs suggesting conversion may be needed (dense adhesions, bleeding, unclear anatomy) or null
}"""

SHORT_TERM_JSON_SCHEMA = """Given the deep thought analyses from the last ~5 minutes, produce ONLY valid JSON with:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "anatomical_location": string,           // Regions covered
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER video quality
  "operative_phases_covered": [string],    // Phases completed in this 5-minute window
  "conversion_assessment": string          // Assessment of whether conversion to open is indicated or null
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
    "description": string,            // Detailed finding description
    "type": string,                   // adhesions, inflammation, mass, fluid_collection, tissue_abnormality, normal_anatomy
    "location": string,               // Anatomical location
    "severity": string,               // mild, moderate, severe or null
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc. or null
    "technique": string,              // clipping, stapling, division, dissection, suturing, hemostasis, extraction
    "details": string,                // Specifics (clip count, stapler type/color, suture technique)
    "instruments_used": [string],
    "structure": string,              // What structure was acted upon
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "port_placement": {
    "total_ports": integer,
    "configuration": string,          // Description of port positions
    "access_technique": string        // hasson, veress, optical, direct
  },
  "conversion_to_open": {
    "converted": boolean,
    "reason": string                  // or null
  },
  "negative_findings": [string],      // Normal structures confirmed
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during laparoscopic surgical video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Adhesions:**
- Filmy/avascular: Thin, translucent bands easily divided with gentle traction or cautery
- Dense/vascular: Thick, opaque bands with visible blood vessels requiring careful dissection
- Frozen: Tissue planes obliterated, organs fused together, very difficult to separate
- Must distinguish from normal peritoneal reflections and ligaments

**Inflammation:**
- Mild: Slight hyperemia, minor edema
- Moderate: Significant edema, tissue friability, hyperemia with thickening
- Severe: Gangrenous changes, necrosis, perforation, purulent material, tissue destruction
- Must distinguish from normal tissue handling artifact (cautery effect, retraction bruising)

**Masses/Lesions:**
- Solid: Firm, well-defined or infiltrative, relationship to adjacent structures
- Cystic: Fluid-filled, wall characteristics, septations
- Necrotic: Tissue destruction, devascularization
- Must distinguish from normal anatomical structures (lymph nodes, fat pads, omental cake vs normal omentum)

**Fluid Collections:**
- Serous: Clear, straw-colored
- Purulent: Opaque, thick, yellow-green
- Bilious: Green-tinged
- Hemorrhagic: Blood-stained or frank blood
- Must distinguish from irrigation fluid and normal peritoneal fluid

**Tissue Abnormalities:**
- Ischemia: Color change (pale, dusky, mottled), loss of peristalsis in bowel
- Perforation: Full-thickness defect with visible lumen or spillage
- Fibrosis: Dense, white, contracted tissue
- Must distinguish from cautery artifact and normal tissue variation

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Dense vascular adhesions between omentum and anterior abdominal wall",
      "type": "adhesions",
      "location": "anterior abdominal wall, periumbilical",
      "severity": "dense/vascular",
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Thick, opaque bands with visible blood vessels requiring careful dissection"
    }}
  ],
  "negative_findings": [
    "No free fluid in pelvis",
    "Bowel appears non-ischemic with normal color and peristalsis",
    "No masses identified"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal omental fold, not pathologic adhesion"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a laparoscopic surgical video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING LAPAROSCOPIC INTERVENTIONS**

**Adhesiolysis:**
Sharp or energy-device dissection of adhesions. You see instruments engaging adhesion bands, progressively freeing structures. Distinguish from simple retraction or mobilization.

**Clipping:**
Clip applier placing titanium or polymer clips on vessels, ducts, or other tubular structures. Count each distinct clip application. Verify clip is on the intended structure.

**Stapling:**
Endoscopic stapler (linear or circular) firing across tissue — bowel, mesentery, vessels. You see the stapler jaws close, fire (distinct mechanism), and open revealing a staple line. Note cartridge color if visible (vascular = white/gray, tissue = blue/green/gold/black).

**Division/Transection:**
Cutting of a structure (between clips, between staple lines, or with energy). Must see actual tissue separation.

**Dissection:**
Development of tissue planes using sharp, blunt, or energy dissection. Progressive separation of tissue layers. Distinguish from mere retraction.

**Suturing:**
Intracorporeal or extracorporeal knot tying. Needle driver passing suture through tissue, knot formation. Note running vs interrupted, suture material if visible.

**Hemostasis:**
Control of bleeding by cautery, clips, suture, pressure, or hemostatic agents. Must see active bleeding and then its control.

**Specimen Extraction:**
Placement of specimen in retrieval bag, morcellation if applicable, extraction through port site or mini-incision.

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
      "technique": "adhesiolysis",
      "details": "Lysis of dense omental adhesions using Harmonic scalpel",
      "instruments_used": ["harmonic_scalpel", "grasper"],
      "structure": "omental adhesion band",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a laparoscopic surgical video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess operative quality, safety, and procedural completeness for this laparoscopic procedure.

**1. Port Placement Assessment:**
- Number of ports placed
- Configuration and positions
- Access technique (Hasson open, Veress closed, optical)
- Any port-related complications (bleeding, organ injury, subcutaneous emphysema)

**2. Operative Field & Exposure:**
- Pneumoperitoneum adequacy
- Retraction and exposure quality
- Visualization quality (adequate, impaired by adhesions/bleeding/smoke)

**3. Tissue Handling & Dissection Quality:**
- Appropriate tissue plane identification
- Energy device usage (appropriate selection, thermal spread management)
- Hemostasis adequacy throughout
- Tissue integrity maintained (no inadvertent injuries)

**4. Intervention Completeness:**
- Were all identified pathologies addressed?
- Were clips/staples placed appropriately?
- Was hemostasis confirmed before proceeding?
- Was specimen extraction performed properly?

**5. Conversion Assessment:**
- Was the procedure completed laparoscopically?
- If converted to open: reason, timing, appropriateness of decision
- If conversion considered but not done: what factors were present

**6. Closure & Completion:**
- Port site closure (fascial closure of larger ports)
- Desufflation
- Skin closure

**7. Safety Events:**
- Inadvertent injuries (bowel, vascular, ureteral, organ)
- Uncontrolled bleeding episodes
- Thermal injury events
- Lost specimens or dropped clips

**CRITICAL:** Only report what you actually observe. Do not assume steps were completed if not visible in the video.

Respond with JSON:
{{
  "port_placement": {{
    "total_ports": 4,
    "configuration": "Umbilical 12mm, RUQ 5mm, LUQ 5mm, suprapubic 5mm",
    "access_technique": "Hasson open technique",
    "complications": "none"
  }},
  "operative_quality": {{
    "exposure_quality": "adequate",
    "tissue_plane_identification": "correct planes maintained throughout",
    "energy_device_appropriate": true,
    "hemostasis_adequate": true,
    "notes": "Clean dissection with appropriate use of energy"
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null,
    "conversion_considered": false
  }},
  "procedure_completeness": {{
    "all_pathology_addressed": true,
    "specimen_extraction_performed": true,
    "hemostasis_confirmed": true,
    "port_sites_closed": true,
    "notes": "Procedure completed laparoscopically without complication"
  }},
  "safety_events": [],
  "timeline": {{
    "first_port_placed": "HH:MM:SS",
    "operative_start": "HH:MM:SS",
    "specimen_extracted": "HH:MM:SS",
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

RECONCILIATION_PROMPT = """You are the final verification step for laparoscopic surgery documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Adhesions: Confirm severity (filmy vs dense vs frozen), confirm not just normal peritoneal fold
- Inflammation: Confirm severity by tissue quality (edema, hyperemia, friability, necrosis)
- Masses: Confirm presence, characteristics, and relationship to adjacent structures
- Fluid: Confirm type (serous, purulent, bilious, hemorrhagic) and estimated volume
- Tissue abnormality: Confirm ischemia, necrosis, perforation, or other pathology is genuine

**Intervention verification:**
- Clipping: Count clips, verify correct structure, verify clip integrity
- Stapling: Confirm stapler fired, staple line integrity, correct tissue included
- Division: Confirm actual transection occurred (not just instrument positioning)
- Dissection: Confirm progressive tissue separation in correct plane
- Suturing: Confirm needle passage, knot completion
- Hemostasis: Confirm bleeding was controlled
- Extraction: Confirm specimen removed from abdomen

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a clip count was off by one but clipping clearly occurred, INCLUDE with corrected count
- Only REJECT if the intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE (Laparoscopic Procedures):**
- 49320: Diagnostic laparoscopy
- 44970: Laparoscopic appendectomy
- 44180-44238: Laparoscopic colectomy/enterolysis
- 47562-47564: Laparoscopic cholecystectomy (with/without cholangiogram/CBD exploration)
- 43280-43289: Laparoscopic fundoplication/hiatal hernia
- 43644-43645: Laparoscopic gastric bypass/restrictive procedure
- 49505-49659: Laparoscopic hernia repair (inguinal, ventral, incisional)
- 38120: Laparoscopic splenectomy
- 60650: Laparoscopic adrenalectomy
- ICD-10: K-codes (digestive), N-codes (genitourinary), C/D-codes (neoplasms), R-codes (symptoms)

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Dense vascular adhesions, anterior abdominal wall to omentum",
      "type": "adhesions",
      "location": "anterior abdominal wall",
      "severity": "dense/vascular",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "adhesiolysis",
      "details": "Lysis of dense adhesions using Harmonic scalpel",
      "instruments_used": ["harmonic_scalpel"],
      "structure": "omental adhesion",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "No free intraperitoneal fluid identified",
    "Bowel examined — no ischemia or injury",
    "Liver surface normal"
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
    "cpt_codes": [{{"code": "44970", "description": "Laparoscopic appendectomy", "justification": "Complete laparoscopic appendectomy with specimen extraction confirmed"}}],
    "icd10_codes": [{{"code": "K35.80", "description": "Unspecified acute appendicitis without abscess", "justification": "Acutely inflamed appendix confirmed on laparoscopic visualization"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a laparoscopic surgical procedure.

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
- Identify the specific procedure performed (appendectomy, colectomy, hernia repair, etc.)
- Include: port placement and configuration, patient positioning if apparent
- Include: key anatomical findings, pathology encountered, normal structures confirmed
- Include: technique details (instruments, energy devices, clip/staple use)
- Include: specimen extraction method and site
- Include: conversion status (completed laparoscopically or converted and why)
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Laparoscopic appendectomy was performed for acute appendicitis. Pneumoperitoneum was established via Hasson technique at the umbilicus, and two additional 5mm ports were placed in the suprapubic and left lower quadrant positions. Initial survey revealed an acutely inflamed appendix with moderate periappendiceal inflammation and filmy adhesions to the right pelvic sidewall. The mesoappendix was divided using a Harmonic scalpel with adequate hemostasis. The base of the appendix was secured with two Endoloop ligatures proximally and one distally, and the appendix was divided between them. The specimen was placed in an Endobag and extracted through the umbilical port site. The operative field was irrigated and hemostasis confirmed. The procedure was completed laparoscopically without complication."

**BAD EXAMPLE:**
"Lap appy done. Appendix removed. Ports placed."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a laparoscopic surgical procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, operative phase, instruments, anatomy
- Deep (60s windows): Detailed dissection technique, pathology classification, intervention details
- Short (5min windows): Aggregated phase progression, cumulative safety assessment
- Long (15min windows): Comprehensive summaries with findings, interventions, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Identify the specific laparoscopic procedure performed
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Document port placement configuration
- Include negative findings (normal structures confirmed)
- Include conversion assessment
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "procedure_identified": "e.g., laparoscopic appendectomy, laparoscopic right hemicolectomy",
  "findings": [
    {{
      "id": "F1",
      "description": "Acutely inflamed appendix with periappendiceal fat stranding",
      "type": "inflammation",
      "location": "appendix, right lower quadrant",
      "severity": "moderate",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_2", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "stapled_division",
      "details": "Mesoappendix divided with Harmonic, appendix base secured with Endoloops and divided",
      "instruments_used": ["harmonic_scalpel", "endoloop", "scissors"],
      "structure": "appendix",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "No free intraperitoneal fluid",
    "Remainder of bowel examined — no abnormalities"
  ],
  "port_placement": {{
    "total_ports": 3,
    "configuration": "Umbilical 12mm (camera), suprapubic 5mm, LLQ 5mm",
    "access_technique": "Hasson"
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null
  }},
  "instruments_detected": ["grasper", "harmonic_scalpel", "endoloop", "scissors", "specimen_bag"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "44970", "description": "Laparoscopic appendectomy", "justification": "string"}}],
    "icd10_codes": [{{"code": "K35.80", "description": "Acute appendicitis", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_2 reported mild inflammation, Long_1 reported moderate", "resolution": "Used moderate per Long tier (more context)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated laparoscopic surgery report against the actual video.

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
5. If verified but details need correction (e.g., severity grade), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For clipping: Count clips, verify correct structure
4. For stapling: Confirm stapler fired, correct tissue included
5. For division: Confirm actual transection occurred
6. For dissection: Confirm progressive tissue separation in correct plane
7. For suturing: Confirm needle passage and knot completion
8. For hemostasis: Confirm bleeding controlled
9. For extraction: Confirm specimen removed

**PORT PLACEMENT VERIFICATION:**
- Count visible ports in the video
- Verify positions match the report
- Note access technique if visible

**CONVERSION VERIFICATION:**
- Was the procedure completed laparoscopically as claimed?
- Or was conversion to open required?

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "procedure_confirmed": "e.g., laparoscopic appendectomy",
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Acutely inflamed appendix confirmed",
      "type": "inflammation",
      "location": "appendix",
      "severity": "moderate",
      "timestamp": "MM:SS",
      "verification_note": "Edematous, hyperemic appendix with periappendiceal fat stranding visible"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "appendectomy",
      "details": "Mesoappendix divided, base ligated and divided, specimen extracted",
      "instruments_used": ["harmonic_scalpel", "endoloop"],
      "structure": "appendix",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Complete appendectomy observed with proper technique"
    }}
  ],
  "verified_negative_findings": [
    "No free fluid — pelvis dry on inspection at 02:30"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "Small amount of pelvic free fluid",
      "type": "fluid_collection",
      "location": "pelvis",
      "severity": "mild",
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
  "port_placement": {{
    "total_ports": 3,
    "configuration": "Umbilical 12mm, suprapubic 5mm, LLQ 5mm",
    "access_technique": "Hasson",
    "complications": "none"
  }},
  "conversion_to_open": {{
    "converted": false,
    "reason": null
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "44970", "description": "Laparoscopic appendectomy", "justification": "Complete laparoscopic appendectomy confirmed"}}],
    "icd10_codes": [{{"code": "K35.80", "description": "Acute appendicitis without abscess", "justification": "Acutely inflamed appendix confirmed on visualization"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a laparoscopic surgical procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Identify the specific laparoscopic procedure performed
- Include: port placement and access technique, patient positioning if known
- Include: initial survey findings and key anatomical observations
- Include: pathology encountered with severity and location
- Include: all interventions with technique details (instruments, energy devices, clip/staple use)
- Include: specimen extraction method and site
- Include: conversion status
- Include: hemostasis confirmation and closure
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
        "procedure_type": {"type": "STRING", "description": "Specific laparoscopic procedure identified (e.g., laparoscopic appendectomy, laparoscopic right hemicolectomy)"},
        "anatomical_region": {"type": "STRING", "description": "Primary anatomical region (e.g., right lower quadrant, upper abdomen, pelvis)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive clinical narrative of the procedure"},

        # Port placement
        "port_placement": {
            "type": "OBJECT",
            "description": "Port placement configuration",
            "properties": {
                "total_ports": {"type": "INTEGER"},
                "configuration": {"type": "STRING", "description": "Port positions and sizes"},
                "access_technique": {"type": "STRING", "description": "Hasson, Veress, optical, direct"},
                "complications": {"type": "STRING"},
            },
        },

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

        # Conversion
        "conversion_to_open": {
            "type": "OBJECT",
            "properties": {
                "converted": {"type": "BOOLEAN"},
                "reason": {"type": "STRING"},
            },
        },

        # Findings
        "findings": {
            "type": "ARRAY",
            "description": "All pathology findings",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Finding ID (F1, F2, etc.)"},
                    "description": {"type": "STRING"},
                    "type": {"type": "STRING", "description": "adhesions, inflammation, mass, fluid_collection, tissue_abnormality"},
                    "location": {"type": "STRING"},
                    "severity": {"type": "STRING", "description": "mild, moderate, severe"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },

        # Negative findings
        "negative_findings": {
            "type": "ARRAY",
            "description": "Structures examined and found normal",
            "items": {"type": "STRING"},
        },

        # Interventions
        "techniques_performed": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Intervention ID (I1, I2, etc.)"},
                    "name": {"type": "STRING"},
                    "finding_id": {"type": "STRING", "description": "Links to finding (F1, F2, etc.)"},
                    "technique": {"type": "STRING"},
                    "details": {"type": "STRING"},
                    "structure": {"type": "STRING", "description": "Structure acted upon"},
                    "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["name"],
            },
        },

        "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
        "energy_devices": {
            "type": "ARRAY",
            "description": "Energy devices used (monopolar, bipolar, harmonic, vessel sealer, etc.)",
            "items": {"type": "STRING"},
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
                "modifiers": {"type": "ARRAY", "items": {"type": "STRING"}},
            },
            "required": ["cpt_codes", "icd10_codes"],
        },

        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},
        "estimated_blood_loss": {"type": "STRING"},
    },
    "required": [
        "procedure_type",
        "procedure_summary",
        "findings",
        "negative_findings",
        "billing_codes",
    ],
}
