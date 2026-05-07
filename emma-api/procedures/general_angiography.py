"""
General Image-Guided Therapy / Angiography Procedure Configuration

Supports: ANY image-guided interventional procedure — coronary angiography,
peripheral vascular intervention, embolization, TAVR, interventional oncology,
neuro-intervention, dialysis access, venous intervention, aortic repair, etc.

This is the broad "catch-all" schema for any cath lab or IR suite video.
It is fluoroscopy-aware (FOU: grayscale imaging, contrast dynamics, catheter-based
interventions, radiation tracking) but NOT procedure-specific.

Target vendor: Philips (Azurion/AlluraClarity systems), adaptable to Siemens/GE
Video content: fluoroscopic X-ray video from interventional cardiology/radiology/neuro

Key domain knowledge:
- C-arm projection geometry (LAO/RAO, cranial/caudal, oblique)
- Contrast dynamics (filling, washout, delayed filling, collateral flow)
- Catheter-based device recognition (guidewires, balloons, stents, coils, valves)
- OSD data extraction (dose, frame rate, angles, acquisition mode)
- Radiation safety awareness (fluoroscopy time, DAP, air kerma)

NOT included (procedure-specific modules should cover these):
- Coronary-specific anatomy (LAD, LCx, RCA, diagonal branches)
- ACC/AHA lesion classification
- TIMI flow grading
- SYNTAX score
- Coronary dominance
"""

PROCEDURE_NAME = "Image-Guided Therapy (General)"

PROCEDURE_CONTEXT = "[PROCEDURE: Image-guided interventional procedure]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live image-guided interventional procedure on a fluoroscopy system.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of fluoroscopic video. Document:
1. Current procedural phase (vascular access, catheter navigation, diagnostic angiography, lesion/target assessment, wire advancement, device deployment, post-deployment assessment, hemostasis/closure)
2. Vascular territory visible (arterial, venous, or both) and anatomical region (thoracic, abdominal, pelvic, extremity, cerebral, cervical)
3. C-arm projection angles from OSD (LAO/RAO degrees, cranial/caudal degrees) — critical for anatomical orientation
4. Contrast injection status: pre-contrast, contrast filling, contrast washout, no contrast (guidewire/device work)
5. Devices/instruments visible: guidewire, catheter (type if identifiable), balloon, stent, coil, embolic agent delivery, valve prosthesis, sheath, microcatheter, snare, filter
6. OSD data: frame rate, acquisition mode (stored fluoro vs cine), radiation dose readout, patient data if visible

Note: Table panning, contrast washout, respiratory motion, ECG-gated artifacts, and collimator adjustment are normal — not safety concerns.
Note: List devices you see, but do not infer that a deployment completed just because a device is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing fluoroscopic video from an image-guided interventional procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Vessels:**
- Vascular territory: arterial or venous, anatomical region
- Vessel caliber: large (aorta, vena cava), medium (iliac, femoral, renal, hepatic, splenic, mesenteric, subclavian, carotid), or small (distal branches, tumor feeders, microvascular)
- Describe visible vessels by location and relative size — do NOT use procedure-specific classification systems
- Note any collateral pathways or variant anatomy visible

**Lesion / Target Characterization (if visible):**
- Stenosis: estimated percentage narrowing (visual estimate)
- Occlusion: complete or partial, length if estimable
- Aneurysm: saccular or fusiform, estimated dimensions
- Tumor vascularity: hypervascular, hypovascular, tumor blush
- Thrombus: filling defect, vessel cutoff
- Calcification: none, mild, moderate, severe (visible on fluoro without contrast)
- AV malformation: nidus, feeding arteries, draining veins

**Intervention Details (only if clearly performed):**
- Angioplasty: balloon size if readable, inflation, result
- Stent/stent-graft deployment: type/size if readable, deployment, expansion
- Embolization: embolic agent (coils, particles, glue, microspheres), target vessel
- Thrombectomy/thrombolysis: device type, technique
- Valve deployment: prosthesis type, positioning, release
- Biopsy/drainage: needle/catheter placement, sampling
- Filter placement/retrieval: device type, position

**Projection Tracking:**
- Document C-arm angles (LAO/RAO, cranial/caudal) for each angiographic run
- Note if subtraction angiography (DSA) is being used
- Note if roadmap mode is active

**OSD Data:** Read frame rate, acquisition mode, radiation dose, C-arm angles, contrast injector data if visible.

**Instrument visibility vs intervention completion:**
A device being positioned is NOT the same as a deployment being performed.
You must witness the intervention actually complete to document it.

**Flow Assessment:**
- Presence or absence of antegrade flow
- Delayed filling or slow washout
- Complete occlusion (no flow beyond lesion)
- Collateral filling patterns
- Post-intervention flow improvement or degradation

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (dissection, perforation, vessel rupture, contrast extravasation, air embolism, no-reflow, device migration/embolization) — NEVER imaging artifacts
- Table panning, contrast washout, respiratory motion, ECG-gated artifacts, collimator adjustment are normal fluoroscopy, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of an image-guided interventional procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Procedural phase progression
- Vascular territories interrogated and from which projections
- Lesions or targets identified with characterization
- Devices deployed or interventions completed
- Flow assessments (pre- and post-intervention if applicable)
- Cumulative contrast usage and radiation exposure trends from OSD
- Running safety assessment

**Projection Correlation:**
Correlate observations across different C-arm angles to confirm vessel identification and lesion/target location. The same anatomy may appear different from different projections due to vessel overlap and foreshortening.

**Important:** Only include interventions that were directly observed being performed. If sources mention a device but don't show the deployment completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of an image-guided interventional procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** — assign IDs (F1, F2), include vessel/target, characterization (stenosis %, occlusion, aneurysm dimensions, tumor vascularity), timestamps, projections used
2. **Interventions** — assign IDs (I1, I2), link to finding IDs, include device type/size, deployment details, pre/post flow assessment
3. **Vessel Survey** — which territories were interrogated, from which projections, any variant anatomy noted
4. **Quality Metrics** — fluoroscopy time estimates, contrast volume trends, number of cine/DSA runs, radiation dose from OSD if readable
5. **Vascular Access** — access site (femoral, radial, brachial, jugular, other), sheath size, catheter selection

**Flow Assessment Reference:**
- No flow: complete occlusion, no contrast passage
- Reduced flow: delayed filling, slow washout, partial obstruction
- Normal flow: brisk filling and washout, no delay
- Improved flow: restoration of flow after intervention

**Lesion/Target Characterization:**
- Stenosis: percentage narrowing, morphology (concentric, eccentric, diffuse, focal)
- Occlusion: complete/partial, length, collaterals present
- Aneurysm: type (saccular/fusiform), dimensions, neck width
- Tumor: vascularity pattern, feeding vessels, blush characteristics
- AVM: nidus size, feeders, draining veins, flow dynamics

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (dissection, perforation, vessel rupture, contrast extravasation, air embolism, no-reflow, device migration) — NEVER imaging artifacts
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 36200-36248 (vascular catheterization), 37220-37239 (peripheral revascularization), 37241-37244 (embolization), 75600-75893 (angiography), 36901-36906 (dialysis circuit), 33361-33369 (TAVR)
- ICD-10: I70.x (atherosclerosis), I74.x (arterial embolism), I77.x (arterial disorders), I82.x (venous thrombosis), K76.6 (portal hypertension), D18.x (hemangioma/vascular malformation)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from an image-guided interventional procedure.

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
- safety_flags are ONLY for clinical concerns (dissection, perforation, vessel rupture, contrast extravasation, no-reflow, device migration) — NEVER imaging artifacts
- Always capture C-arm angles and OSD data when visible
- Track flow changes pre/post any intervention

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **vascular_access**: access site, sheath size, catheter selection

3. **vascular_anatomy**: vessel territories surveyed, variant anatomy, projections used

4. **findings** array - for each lesion/target:
   - id: F1, F2, etc.
   - location: anatomical description
   - characterization: stenosis %, occlusion, aneurysm, tumor vascularity, etc.
   - flow_status: pre-intervention flow assessment
   - projections_assessed
   - timestamp

5. **interventions** array - for each intervention:
   - id: I1, I2, etc.
   - finding_id: which finding (F1, F2) or null
   - technique, device, details
   - flow_pre, flow_post
   - timestamp_start, timestamp_end

6. **quality_metrics**: fluoroscopy_time, contrast_volume, cine_runs, radiation_dose

7. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the procedure report.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying vascular lesions and targets detected during image-guided interventional procedure video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this a TRUE FINDING? A real lesion/target confirmed across projections with consistent appearance and contrast dynamics.
2. Or is this a FALSE POSITIVE? Vessel overlap, foreshortening artifact, catheter-induced spasm, external compression, or normal anatomy.

**WHAT MAKES A TRUE FINDING:**
- Consistent appearance visible across multiple projections/frames
- Stenosis: persistent narrowing with altered contrast dynamics distal to the lesion
- Occlusion: abrupt vessel cutoff with absence of distal filling (or collateral reconstitution)
- Aneurysm: persistent saccular or fusiform dilation beyond the vessel wall
- Tumor vascularity: persistent abnormal blush, neovascularity, tumor staining
- Calcification visible at the lesion site on native fluoroscopy (without contrast)
- Persists across respiratory and cardiac cycles

**WHAT IS NOT A TRUE FINDING:**
- Vessel overlap: two vessels crossing in 2D projection — check orthogonal view
- Foreshortening: vessel running toward/away from X-ray source appears shortened, can simulate stenosis
- Catheter-induced spasm: transient narrowing at catheter tip, resolves spontaneously
- External compression: adjacent structure compressing vessel (ribs, spine, soft tissue)
- Contrast streaming: incomplete contrast opacification mimicking reduced flow
- Branch point artifact: apparent narrowing at bifurcation due to vessel overlap
- Single-frame finding not reproducible across runs
- Bowel gas or other non-vascular radiopaque structures

**BE CONSERVATIVE:** If unsure whether a finding is true pathology vs artifact, err on the side of NOT including it. False positives in procedure reports are worse than false negatives.

For each TRUE finding, document location, characterization, flow status, and projection(s).
Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "location": "proximal right superficial femoral artery",
      "characterization": "80% eccentric stenosis, moderate calcification",
      "flow_status": "reduced — delayed filling distally",
      "projections_assessed": ["AP", "LAO 30"],
      "timestamp": "MM:SS",
      "reasoning": "Consistent eccentric narrowing in both projections with delayed distal filling"
    }}
  ],
  "negative_findings": [
    "Common iliac arteries — patent bilaterally, no stenosis",
    "Profunda femoris — normal caliber, brisk flow"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Vessel overlap between two branch vessels — on orthogonal view the vessel appears patent"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of an image-guided interventional procedure video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING IMAGE-GUIDED INTERVENTIONS**

**Balloon Angioplasty:**
A balloon catheter is inflated within a stenotic vessel. You see balloon markers, inflation (balloon becomes visible between markers), waist disappearance if successful, and deflation.

**Stent / Stent-Graft Deployment:**
A stent mounted on a balloon or self-expanding within a delivery sheath is positioned and deployed. For balloon-expandable: markers separate as balloon inflates. For self-expanding: outer sheath retracted to release stent. The stent is permanently implanted.

**Embolization:**
Embolic material (coils, particles, glue, microspheres) is delivered through a catheter to occlude a target vessel. You may see coil deployment (coil forming in vessel), particle injection (contrast-embolic mixture), or glue cast formation. Successful embolization shows reduced or absent flow in the target vessel.

**Thrombectomy / Thrombolysis:**
Mechanical or aspiration thrombectomy device advanced through thrombus, or thrombolytic agent infused. Visible as device passes through clot or catheter positioned for infusion.

**Valve Deployment (TAVR, etc.):**
Prosthetic valve positioned and deployed across the native valve. Visible balloon expansion or self-expanding frame deployment. Post-deployment angiography assesses position and paravalvular leak.

**Filter Placement / Retrieval:**
IVC filter or embolic protection device deployed or retrieved. Visible as device released from delivery sheath or captured by retrieval device.

**Drainage / Access Procedures:**
Needle advancement, wire placement, tract dilation, catheter/drain placement. Visible as sequential access and dilation steps.

**CRITICAL DISTINCTION:**
- Device positioning/advancement is NOT an intervention completion
- Balloon must inflate and deflate for angioplasty to count
- Stent must deploy (markers separate or sheath retracted) for deployment to count
- Coils must detach for embolization to count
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
      "technique": "stent_deployment",
      "device": "8x40mm self-expanding stent",
      "details": "Deployed by sheath retraction, good expansion on completion angiogram",
      "flow_pre": "reduced — delayed filling",
      "flow_post": "brisk antegrade flow restored",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing an image-guided interventional procedure video to assess procedure quality and completeness.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess vascular survey completeness, quality metrics, vascular access, and procedure safety.

**1. Vessel Survey Completeness:**
Based on the apparent procedure type, assess whether the expected vascular territories were adequately interrogated. For each territory visualized, indicate projection(s) used.

Consider the anatomical regions visible in the video:
- Aortic (thoracic, abdominal, bifurcation)
- Upper extremity (subclavian, axillary, brachial, radial, ulnar)
- Lower extremity (iliac, femoral, popliteal, tibial, pedal)
- Visceral (renal, mesenteric, hepatic, splenic)
- Cerebrovascular (carotid, vertebral, intracranial)
- Venous (IVC, iliac veins, femoral veins, hepatic veins, portal system)
- Dialysis circuit (arterial inflow, anastomosis, venous outflow)

**2. Vascular Access:**
- Access site: femoral (right/left), radial (right/left), brachial, jugular, other
- Sheath size: typically 4-24Fr depending on procedure
- Catheters used: diagnostic (pigtail, Cobra, SOS Omni, Simmons, H1, etc.)
- Guide catheters/sheaths: long sheaths, guiding catheters, crossover sheaths

**3. Quality Metrics from OSD:**
- Fluoroscopy time: read from system OSD
- Radiation dose: DAP (dose area product) or air kerma readings
- Contrast observations: injector data if visible, estimate total volume
- Number of cine acquisition runs
- Number of DSA (digital subtraction angiography) runs
- Number of stored fluoro runs

**4. Procedure Safety Assessment:**
- Any evidence of dissection (intimal flap, contrast staining in vessel wall)
- Perforation / vessel rupture (contrast extravasation outside vessel wall)
- No-reflow phenomenon (absent flow after intervention in previously patent vessel)
- Air embolism (lucent bubbles in contrast column)
- Device migration or embolization (stent, coil, or filter displacement)
- Contrast extravasation at access site
- Non-target embolization (embolic material in unintended vessel)

**CRITICAL:** Only report what you actually observe in the video and OSD. Do not assume quality metrics not visible on screen.

Respond with JSON:
{{
  "vessel_survey": {{
    "territories_interrogated": [
      {{"territory": "right common iliac", "projections": ["AP", "LAO 20"]}},
      {{"territory": "right SFA", "projections": ["AP", "lateral"]}}
    ],
    "survey_adequate_for_procedure": true,
    "territories_not_visualized": ["left lower extremity — not target of procedure"]
  }},
  "vascular_access": {{
    "access_site": "right common femoral artery",
    "sheath_size": "6Fr",
    "catheters_used": ["pigtail", "Cobra C2"],
    "guide_catheter_or_sheath": "6Fr x 45cm sheath"
  }},
  "quality_metrics": {{
    "fluoroscopy_time": "18 minutes",
    "radiation_dose": "DAP 52 Gy.cm2",
    "contrast_volume_estimate": "120mL",
    "cine_runs_count": 8,
    "dsa_runs_count": 6,
    "stored_fluoro_runs_count": 4
  }},
  "safety_assessment": {{
    "dissection": "none observed",
    "perforation": "none observed",
    "no_reflow": "none observed",
    "air_embolism": "none observed",
    "device_migration": "none observed",
    "non_target_embolization": "none observed",
    "overall": "no complications identified"
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for image-guided interventional procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- Use video position to seek to verify findings

---

**FINDINGS TO VERIFY**

The following findings were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Lesions / Targets:**
{lesion_claims}

**Interventions:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm the finding or explain what you observe instead

**Lesion / Target verification:**
- Is there actually a lesion at this location? Check from multiple projections if available.
- Distinguish true pathology from: vessel overlap, foreshortening, catheter spasm, contrast streaming, external compression
- Verify characterization (stenosis severity, occlusion extent, aneurysm dimensions)
- Verify flow status by observing contrast dynamics

**Intervention verification:**
- For balloon angioplasty: balloon inflation visible, waist noted/resolved
- For stent deployment: markers/device visible, deployment confirmed, expansion seen
- For embolization: embolic material delivered, target vessel flow reduced/eliminated
- For thrombectomy: device passes visible, flow improvement
- For valve deployment: prosthesis positioned, deployed, post-deployment assessment
- For filter/device placement: device released at intended location

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a characterization was slightly off but the finding is real, INCLUDE with corrected details
- Only REJECT if the finding genuinely does not exist (artifact, overlap, spasm, misidentification)

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 36200-36248: Vascular catheterization (arterial/venous, selective/superselective)
- 37220-37235: Lower extremity revascularization (angioplasty, stent, atherectomy)
- 37236-37239: Open/percutaneous stent placement (non-coronary)
- 37241-37244: Embolization (arterial, venous, organ-specific)
- 75600-75774: Angiography (aortography, selective arteriography by territory)
- 75820-75893: Venography
- 36901-36906: Dialysis circuit interventions
- 33361-33369: TAVR
- I70.x: Atherosclerosis by site
- I74.x: Arterial embolism and thrombosis
- I77.x: Other disorders of arteries (aneurysm, dissection, fistula)
- I82.x: Venous embolism and thrombosis
- K76.6: Portal hypertension
- D18.x: Hemangioma / vascular malformation

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "location": "proximal right SFA",
      "characterization": "80% eccentric stenosis, moderate calcification",
      "flow_status": "reduced — delayed filling distally",
      "projections_assessed": ["AP", "LAO 30"],
      "timestamp": "MM:SS"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "stent_deployment",
      "device": "8x40mm self-expanding nitinol stent",
      "flow_pre": "reduced — delayed filling",
      "flow_post": "brisk antegrade flow restored",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS"
    }}
  ],
  "negative_findings": [
    "Common iliac arteries — patent bilaterally, no stenosis",
    "Profunda femoris — normal caliber, brisk flow"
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
    "cpt_codes": [{{"code": "37228", "description": "Revascularization, lower extremity, tibial/peroneal, with stent", "justification": "Stent deployed in right SFA — verified"}}],
    "icd10_codes": [{{"code": "I70.211", "description": "Atherosclerosis of native arteries of extremities with intermittent claudication, right leg", "justification": "80% right SFA stenosis confirmed"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for an image-guided interventional procedure.

**VIDEO:** {video_duration_formatted}

**VERIFIED FINDINGS:**
{verified_findings}

**QUALITY METRICS:**
{quality_metrics}

**OBSERVATIONS FROM ANALYSIS:**
{tier_summary}

**TASK:** Write a concise clinical procedure report summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: vascular access (site, sheath size), catheter selection
- Include: vascular territories interrogated, any variant anatomy
- Include: each significant finding with location, characterization, flow status
- Include: each intervention with device details and flow result
- Include: negative findings (territories without significant pathology)
- Include: quality metrics (fluoroscopy time, contrast volume, radiation dose) if available
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like a catheterization/procedure report

**GOOD EXAMPLE:**
"Right common femoral artery access was obtained with a 6Fr sheath. Diagnostic angiography of the right lower extremity revealed patent common and external iliac arteries. An 80% eccentric stenosis was identified in the proximal right superficial femoral artery with delayed distal filling. The profunda femoris and popliteal artery were patent. Angioplasty was performed using a 6x40mm balloon followed by deployment of an 8x40mm self-expanding nitinol stent with excellent angiographic result and restoration of brisk inline flow to the foot. Total fluoroscopy time was 18 minutes with approximately 120mL contrast and DAP of 52 Gy.cm2."

**CRITICAL: Trust the verified findings data.** Do not infer or assume interventions not listed.
Do not contradict the structured data.

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# JSON Schema Instructions
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (diagnostic angiography, device deployment, embolization, etc.)
  "anatomical_region": string,        // Anatomical region: thoracic, abdominal, pelvic, lower_extremity, upper_extremity, cerebral, cervical
  "procedural_phase": string,         // vascular_access, catheter_navigation, diagnostic_angiography, target_assessment, wire_advancement, device_deployment, post_deployment, embolization, hemostasis
  "projection": string,               // C-arm angles from OSD (e.g., "RAO 30 caudal 20") or null
  "contrast_status": string,          // pre_contrast, contrast_filling, contrast_washout, no_contrast
  "acquisition_mode": string,         // stored_fluoro, cine, dsa, roadmap, or null
  "instruments_detected": [string],   // Only devices clearly visible
  "osd_data": string,                 // Radiation dose, frame rate, or other OSD readings if visible
  "safety_flags": [string]            // ONLY clinical concerns (dissection, perforation, vessel rupture, contrast extravasation, air embolism, no-reflow, device migration) — NEVER imaging artifacts
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_region": string,        // Anatomical region and vascular territory
  "instruments_detected": [string],   // Only devices clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER imaging artifacts
  "brief_event": string,              // 3-5 word summary for timeline
  "procedural_phase": string,         // Current phase
  "projection": string,               // C-arm angles (e.g., "RAO 30 caudal 20")
  "acquisition_mode": string,         // stored_fluoro, cine, dsa, roadmap
  "lesion_detail": {                  // Include only if lesion/target observed
    "location": string,               // Anatomical description (e.g., "proximal right SFA", "left hepatic artery")
    "type": string,                   // stenosis, occlusion, aneurysm, tumor_vascularity, avm, thrombus
    "severity": string,               // Percentage for stenosis, dimensions for aneurysm, extent for occlusion
    "calcification": string,          // none, mild, moderate, severe
    "morphology_notes": string        // Eccentric, concentric, focal, diffuse, saccular, fusiform, etc.
  },
  "intervention_observed": {          // Include only if intervention actually completed
    "technique": string,              // angioplasty, stent_deployment, embolization, thrombectomy, valve_deployment, filter_placement, drainage
    "device": string,                 // Device type/size if readable
    "details": string,                // Pressure, result, embolic agent, etc.
    "flow_pre": string,               // Flow assessment before intervention
    "flow_post": string,              // Flow assessment after intervention
    "timestamp_start": string,
    "timestamp_end": string
  },
  "contrast_dynamics": {              // Include when contrast injection observed
    "injection_territory": string,    // Which vascular territory was injected
    "filling_pattern": string,        // normal, delayed, incomplete, collateral_filling, tumor_blush, extravasation
    "flow_observed": string           // Description of flow (brisk, delayed, absent, collateral-dependent)
  }
}"""

SHORT_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "anatomical_region": string,             // Vascular territories covered
  "instruments_detected": [string],        // Unique devices across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER imaging artifacts
  "territories_interrogated": [string],    // Territories seen with contrast injection (e.g., "right SFA from AP and lateral")
  "projections_used": [string],            // C-arm angles used in this window
  "cumulative_contrast_observations": string,  // Trend in contrast usage if OSD data available
  "flow_summary": string                   // Summary of flow assessments observed
}"""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Comprehensive summary; <= 300 words
  "primary_activity": string,         // Couple sentences summarizing key activities
  "anatomical_region": string,        // Vascular territories covered
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                     // F1, F2, etc.
    "location": string,               // Anatomical description (e.g., "proximal right SFA", "celiac trunk")
    "type": string,                   // stenosis, occlusion, aneurysm, tumor_vascularity, avm, thrombus
    "severity": string,               // Percentage for stenosis, dimensions for aneurysm, extent for occlusion
    "calcification": string,          // none, mild, moderate, severe
    "morphology": string,             // Concentric, eccentric, focal, diffuse, saccular, fusiform
    "flow_status": string,            // Flow assessment (brisk, delayed, absent, collateral-dependent)
    "projections_assessed": [string], // C-arm angles used to assess this finding
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc. or null
    "technique": string,              // angioplasty, stent_deployment, embolization, thrombectomy, valve_deployment, filter_placement, drainage
    "device": string,                 // Device type and size (e.g., "8x40mm self-expanding stent", "6x40mm PTA balloon")
    "details": string,                // Deployment details, inflation pressure, embolic agent, result
    "flow_pre": string,               // Flow assessment before intervention
    "flow_post": string,              // Flow assessment after intervention
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "vessel_survey": {
    "territories_interrogated": [string],   // All territories seen with contrast
    "variant_anatomy": string,              // Any variant anatomy noted or null
    "projections_used": [string],           // All C-arm angles used
    "collaterals_observed": string          // Description of collateral flow if seen
  },
  "vascular_access": {
    "access_site": string,            // femoral, radial, brachial, jugular, etc.
    "sheath_size": string,            // e.g., "6Fr", "7Fr", "12Fr"
    "catheter_selection": string      // Catheters used (e.g., "pigtail, Cobra C2, microcatheter")
  },
  "quality_metrics": {
    "fluoroscopy_time_estimate": string,  // Estimate from OSD if visible
    "contrast_observations": string,      // Contrast volume trends from OSD
    "cine_runs_count": integer,           // Number of cine acquisitions observed
    "dsa_runs_count": integer,            // Number of DSA runs observed
    "radiation_dose_reading": string      // DAP or air kerma from OSD if readable
  },
  "negative_findings": [string],      // Territories examined and found without significant pathology
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from an image-guided interventional procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this fluoroscopic video at different granularities:
- Active (15s windows): Quick observations, procedural phase, C-arm angles, contrast status, devices visible
- Deep (60s windows): Detailed lesion/target characterization, intervention details, projection tracking, flow assessment
- Short (5min windows): Aggregated territory survey, projection correlation, flow summaries
- Long (15min windows): Comprehensive summaries with findings, interventions, quality metrics, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**PROJECTION DEDUPLICATION (CRITICAL):**
The same lesion appears different from different C-arm angles. When multiple tiers report findings in the same vessel/location from different projections, consolidate into a SINGLE finding with all projections listed. Use the most severe characterization (worst-case view).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Correlate findings across projections — same lesion from different angles is ONE finding
- Use worst-case characterization across projections
- Track flow changes pre/post each intervention
- Consolidate vascular access details (site, sheath, catheters)
- Include territory survey completeness
- Include quality metrics from OSD readings
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "location": "proximal right SFA",
      "type": "stenosis",
      "severity": "80%",
      "calcification": "moderate",
      "morphology": "eccentric",
      "flow_status": "reduced — delayed filling distally",
      "projections_assessed": ["AP", "LAO 30"],
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "deep_5", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "stent_deployment",
      "device": "8x40mm self-expanding nitinol stent",
      "details": "Deployed by sheath retraction, good expansion",
      "flow_pre": "reduced — delayed filling",
      "flow_post": "brisk antegrade flow restored",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_6", "long_1"]
    }}
  ],
  "negative_findings": [
    "Common iliac arteries — patent bilaterally",
    "Profunda femoris — normal caliber, brisk flow"
  ],
  "vessel_survey": {{
    "territories_interrogated": ["aortic bifurcation", "right iliac", "right CFA", "right SFA", "right popliteal", "right tibial"],
    "projections_used": ["AP", "LAO 30", "lateral"],
    "collaterals_observed": "None",
    "variant_anatomy": "None"
  }},
  "vascular_access": {{
    "access_site": "right CFA, antegrade",
    "sheath_size": "6Fr",
    "catheter_selection": "pigtail (aortogram), Cobra C2 (selective)"
  }},
  "quality_metrics": {{
    "fluoroscopy_time_estimate": "18 minutes",
    "contrast_observations": "Approximately 120mL total contrast",
    "cine_runs_count": 8,
    "dsa_runs_count": 6,
    "radiation_dose_reading": "DAP 52 Gy.cm2"
  }},
  "instruments_detected": ["guidewire", "diagnostic_catheter", "sheath", "balloon", "stent"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "37228", "description": "Revascularization, lower extremity, tibial/peroneal, with stent", "justification": "string"}}],
    "icd10_codes": [{{"code": "I70.211", "description": "Atherosclerosis of native arteries of extremities", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 estimated 70% stenosis in proximal SFA, Deep_5 estimated 80% from different projection", "resolution": "Used 80% (worst-case view from AP)", "priority_used": "Worst-case across projections"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated image-guided interventional procedure report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe the anatomy in the stated projection
3. VERIFY: True pathology with consistent appearance across frames, confirmed by contrast dynamics
4. REJECT: Vessel overlap, foreshortening artifact, catheter-induced spasm, external compression, or normal anatomy
5. If verified but details need correction (e.g., stenosis %, flow status), include corrected details

**ANGIOGRAPHIC PITFALLS TO CHECK:**
- Foreshortening: vessel running toward/away from camera appears shortened, can simulate or mask stenosis
- Vessel overlap: two vessels crossing in 2D projection can mimic a stenosis or occlusion
- Catheter-induced spasm: transient narrowing at catheter tip, not fixed disease
- Contrast streaming: incomplete contrast filling can mimic stenosis or reduced flow
- External compression: adjacent structure (rib, spine, tumor) compressing vessel
- Respiratory motion: structures shift with breathing, especially in abdomen/thorax
- Bowel gas overlay: can obscure or mimic vascular findings

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. For balloon angioplasty: Confirm balloon inflation visible, waist disappearance if present
3. For stent deployment: Confirm device visible, deployment confirmed (balloon expansion or sheath retraction)
4. For embolization: Confirm embolic delivery, target vessel flow reduction
5. For thrombectomy: Confirm device passes, flow improvement
6. For valve deployment: Confirm prosthesis positioned and deployed
7. Flow changes: Compare contrast dynamics pre vs post intervention

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan for significant pathology NOT in the consolidated report
- Check all vascular territories visible in the video
- Add any missed findings with new IDs (F_new1, etc.)

**QUALITY METRICS VERIFICATION:**
- Verify OSD readings for fluoroscopy time, radiation dose
- Count cine/DSA runs in the video
- Assess completeness of vascular survey

**BE CONSERVATIVE:** If unsure whether a finding is true pathology vs artifact/overlap/spasm, err on the side of rejecting. False positives in procedure reports are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "location": "proximal right SFA",
      "type": "stenosis",
      "severity": "80%",
      "calcification": "moderate",
      "morphology": "eccentric",
      "flow_status": "reduced — delayed filling distally",
      "projections_assessed": ["AP", "LAO 30"],
      "timestamp": "MM:SS",
      "verification_note": "Stenosis confirmed in both projections, consistent filling defect with delayed distal opacification"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "stent_deployment",
      "device": "8x40mm self-expanding nitinol stent",
      "details": "Stent deployed by sheath retraction, good expansion on completion angiogram",
      "flow_pre": "reduced — delayed filling",
      "flow_post": "brisk antegrade flow restored",
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Stent deployment confirmed — sheath retraction visible, good expansion, brisk inline flow restored"
    }}
  ],
  "verified_negative_findings": [
    "Common iliac arteries — patent bilaterally confirmed",
    "Profunda femoris — normal caliber, brisk flow confirmed"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "location": "distal right popliteal",
      "type": "stenosis",
      "severity": "50%",
      "flow_status": "mildly reduced",
      "timestamp": "MM:SS"
    }}
  ],
  "rejections": [
    {{
      "id": "F3",
      "claimed": "70% stenosis in right common iliac",
      "observation": "Vessel overlap with internal iliac — on oblique view the vessel appears patent"
    }}
  ],
  "vessel_survey": {{
    "territories_interrogated": ["aortic bifurcation", "right iliac", "right CFA", "right SFA", "right popliteal"],
    "survey_adequate": true
  }},
  "vascular_access": {{
    "access_site": "right CFA, antegrade",
    "sheath_size": "6Fr",
    "catheter_selection": "pigtail, Cobra C2"
  }},
  "quality_metrics": {{
    "fluoroscopy_time_estimate": "18 minutes",
    "contrast_observations": "Approximately 120mL",
    "cine_runs_count": 8,
    "dsa_runs_count": 6,
    "radiation_dose_reading": "DAP 52 Gy.cm2"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "37228", "description": "Revascularization, lower extremity, tibial/peroneal, with stent", "justification": "Stent deployed in right SFA — verified"}}],
    "icd10_codes": [{{"code": "I70.211", "description": "Atherosclerosis of native arteries of extremities", "justification": "80% right SFA stenosis confirmed"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for an image-guided interventional procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure report summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: vascular access (site, sheath size), catheter selection
- Include: vascular territories interrogated, any variant anatomy
- Include: each significant finding with location, characterization, flow status
- Include: each intervention with device details and flow result
- Include: negative findings (territories without significant pathology)
- Include: quality metrics (fluoroscopy time, contrast volume, radiation dose) if available
- Mention complications only if clinically significant
- Keep it concise but thorough — this should read like a catheterization/procedure report summary

**GOOD EXAMPLE:**
"Right common femoral artery access was obtained with a 6Fr sheath. Diagnostic angiography of the right lower extremity revealed patent common and external iliac arteries. An 80% eccentric stenosis was identified in the proximal right superficial femoral artery with delayed distal filling and moderate calcification. The profunda femoris and popliteal artery were without significant disease. Percutaneous transluminal angioplasty was performed using a 6x40mm balloon followed by deployment of an 8x40mm self-expanding nitinol stent with excellent angiographic result and restoration of brisk inline flow to the foot. Total fluoroscopy time was 18 minutes with approximately 120mL contrast and DAP of 52 Gy.cm2."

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (peripheral angiography, embolization, TAVR, thrombectomy, dialysis intervention, etc.)"},
        "indication": {"type": "STRING", "description": "Indication for procedure (claudication, acute limb ischemia, hemorrhage, tumor, AVM, access dysfunction, etc.)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive clinical narrative of the procedure"},

        # Vascular Access
        "vascular_access": {
            "type": "OBJECT",
            "description": "Access site and catheter details",
            "properties": {
                "access_site": {"type": "STRING"},  # right_CFA, left_CFA, right_radial, right_IJV, etc.
                "sheath_size": {"type": "STRING"},   # e.g., "6Fr", "12Fr"
                "catheters_used": {"type": "ARRAY", "items": {"type": "STRING"}},  # e.g., ["pigtail", "Cobra C2", "microcatheter"]
                "guide_catheter_or_sheath": {"type": "STRING"},  # e.g., "6Fr x 45cm Destination sheath"
            },
        },

        # Vascular Anatomy
        "vascular_anatomy": {
            "type": "OBJECT",
            "description": "Vessel territories surveyed and anatomy",
            "properties": {
                "territories_interrogated": {"type": "ARRAY", "items": {"type": "STRING"}},
                "variant_anatomy": {"type": "STRING"},
                "projections_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                "collaterals_observed": {"type": "STRING"},
            },
        },

        # Findings
        "findings": {
            "type": "ARRAY",
            "description": "All vascular lesions/targets identified",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},  # F1, F2, etc.
                    "location": {"type": "STRING"},  # Anatomical description
                    "type": {"type": "STRING"},  # stenosis, occlusion, aneurysm, tumor_vascularity, avm, thrombus
                    "severity": {"type": "STRING"},  # Percentage, dimensions, extent
                    "calcification": {"type": "STRING"},  # none, mild, moderate, severe
                    "morphology": {"type": "STRING"},  # eccentric, concentric, focal, diffuse, saccular, fusiform
                    "flow_status": {"type": "STRING"},  # Flow assessment
                    "projections_assessed": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["location", "type"],
            },
        },

        # Interventions
        "interventions": {
            "type": "ARRAY",
            "description": "All interventional steps performed",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},  # I1, I2, etc.
                    "finding_id": {"type": "STRING"},  # F1, F2, etc.
                    "technique": {"type": "STRING"},  # angioplasty, stent_deployment, embolization, thrombectomy, valve_deployment, filter_placement, drainage
                    "device": {"type": "STRING"},  # Device type and size
                    "details": {"type": "STRING"},  # Deployment details, embolic agent, result
                    "flow_pre": {"type": "STRING"},  # Flow assessment before
                    "flow_post": {"type": "STRING"},  # Flow assessment after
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

        # Quality Metrics
        "quality_metrics": {
            "type": "OBJECT",
            "description": "Procedural quality and safety metrics",
            "properties": {
                "fluoroscopy_time": {"type": "STRING"},
                "contrast_volume": {"type": "STRING"},
                "cine_runs_count": {"type": "INTEGER"},
                "dsa_runs_count": {"type": "INTEGER"},
                "radiation_dose": {"type": "STRING"},  # DAP or air kerma
            },
        },

        # Equipment
        "equipment": {
            "type": "OBJECT",
            "properties": {
                "system": {"type": "STRING"},  # e.g., "Philips Azurion"
                "acquisition_modes_used": {"type": "ARRAY", "items": {"type": "STRING"}},  # cine, stored_fluoro, dsa, roadmap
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
        "vascular_access",
        "findings",
        "interventions",
        "quality_metrics",
        "billing_codes",
    ],
}
