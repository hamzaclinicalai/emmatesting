"""
Interventional Angiography Procedure Configuration

Supports: diagnostic coronary angiography, PCI (angioplasty + stenting),
peripheral vascular angiography/intervention, carotid stenting, cerebral angiography.

Target vendor: Philips (Azurion/AlluraClarity systems)
Video content: fluoroscopic X-ray video from interventional cardiology/radiology

Key classification systems:
- ACC/AHA lesion classification (Type A/B1/B2/C)
- TIMI flow grade (0-3)
- Thrombus grade (0-5)
- SYNTAX score components
- Coronary dominance (right/left/co-dominant)

Key quality metrics:
- Fluoroscopy time
- Contrast volume (mL)
- Radiation dose (DAP, air kerma)
- TIMI flow pre/post intervention
"""

PROCEDURE_NAME = "Interventional Angiography"

PROCEDURE_CONTEXT = "[PROCEDURE: Interventional angiography]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live interventional angiography procedure on a Philips system.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of fluoroscopic video. Document:
1. Current procedural phase (vascular access, catheter selection/engagement, diagnostic angiography, lesion assessment, wire crossing, balloon angioplasty, stent deployment, post-deployment assessment, hemostasis/closure)
2. Vessel territory visible (left main, LAD, LCx, RCA, peripheral, carotid, cerebral) and specific branches if identifiable
3. C-arm projection angles from OSD (LAO/RAO degrees, cranial/caudal degrees) — critical for vessel identification
4. Contrast injection status: pre-contrast, contrast filling, contrast washout, no contrast (guidewire/device work)
5. Devices/instruments visible: guidewire, guide catheter, diagnostic catheter, balloon, stent, IVUS/OCT catheter, pressure wire, thrombectomy device
6. OSD data: frame rate, acquisition mode (stored fluoro vs cine), radiation dose readout, patient ID if visible

Note: Table panning, contrast washout, respiratory motion, ECG-gated artifacts, and collimator adjustment are normal — not safety concerns.
Note: List devices you see, but do not infer that a deployment completed just because a device is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing interventional angiography video from a Philips system.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Vessels:**
- Vessel territory: left main, LAD (proximal/mid/distal), diagonal branches (D1/D2), LCx (proximal/distal), obtuse marginals (OM1/OM2), RCA (proximal/mid/distal), PDA, PLV, ramus intermedius
- Coronary dominance if assessable: right-dominant, left-dominant, co-dominant
- For peripheral: aorta, iliac, femoral, popliteal, tibial, renal, mesenteric, subclavian
- For carotid/cerebral: CCA, ICA, ECA, MCA, ACA, PCA, vertebral, basilar

**Lesion Characterization (if stenosis visible):**
- Estimated stenosis percentage (visual estimate)
- ACC/AHA lesion type:
  * Type A: Discrete (<10mm), concentric, readily accessible, smooth contour
  * Type B1: Tubular (10-20mm), eccentric, moderate tortuosity, irregular contour, moderate calcification (1 characteristic)
  * Type B2: Same as B1 but 2+ characteristics
  * Type C: Diffuse (>20mm), total occlusion, severe tortuosity, extremely angulated, degenerated SVG
- Calcification: none, mild, moderate, severe (visible on fluoro without contrast)
- Thrombus: none, possible, definite (thrombus grade 0-5 if assessable)
- TIMI flow grade:
  * 0: No antegrade flow beyond occlusion
  * 1: Faint antegrade flow, incomplete filling
  * 2: Delayed filling, complete but slow contrast clearance
  * 3: Normal flow, complete filling and clearance

**Intervention Details (only if clearly performed):**
- Predilation: balloon size, inflation, result
- Stent deployment: stent type/size if readable, deployment pressure, expansion
- Post-dilation: balloon size, pressure
- Thrombectomy: device type, number of passes
- IVUS/OCT: intravascular imaging performed

**Projection Tracking:**
- Document C-arm angles (LAO/RAO, cranial/caudal) for each angiographic run
- Standard views: RAO cranial (LAD), RAO caudal (LCx/RCA), LAO cranial (LAD/LCx bifurcation), LAO caudal (left main), AP cranial (mid LAD)

**OSD Data:** Read frame rate, acquisition mode, radiation dose, C-arm angles, contrast injector data if visible.

**Instrument visibility vs intervention completion:**
A device being positioned is NOT the same as a deployment being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (coronary dissection, no-reflow, perforation, contrast extravasation, air embolism, catheter-induced spasm) — NEVER imaging artifacts
- Table panning, contrast washout, respiratory motion, ECG-gated artifacts are normal fluoroscopy, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of an interventional angiography procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Procedural phase progression
- Vessels interrogated and from which projections
- Lesions identified with stenosis estimates and classifications
- Devices deployed or interventions completed
- TIMI flow assessments (pre- and post-intervention if applicable)
- Cumulative contrast usage and radiation exposure trends from OSD
- Running safety assessment

**Projection Correlation:**
Correlate observations across different C-arm angles to confirm vessel identification and lesion location. The same vessel segment may appear different from RAO vs LAO projections.

**Important:** Only include interventions that were directly observed being performed. If sources mention a device but don't show the deployment completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of an interventional angiography procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** — assign IDs (F1, F2), include vessel, stenosis %, ACC/AHA type, TIMI flow, calcification, thrombus grade, timestamps, projections used
2. **Interventions** — assign IDs (I1, I2), link to finding IDs, include device type/size, deployment details, pre/post TIMI flow
3. **Vessel Survey** — which vessels were interrogated, from which projections, dominance assessment
4. **Quality Metrics** — fluoroscopy time estimates, contrast volume trends, number of cine runs, radiation dose from OSD if readable
5. **Vascular Access** — access site (femoral/radial), sheath size, guide catheter selection

**TIMI Flow Grade Reference:**
- 0: No antegrade flow beyond occlusion
- 1: Faint antegrade flow, incomplete filling
- 2: Delayed filling, slow contrast clearance
- 3: Normal flow, complete filling and clearance

**ACC/AHA Lesion Classification:**
- Type A: Discrete (<10mm), concentric, smooth, readily accessible
- Type B1: Tubular (10-20mm), eccentric, moderate tortuosity/calcification (1 B-feature)
- Type B2: 2+ B-features
- Type C: Diffuse (>20mm), total occlusion, severe tortuosity, degenerated SVG

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (dissection, no-reflow, perforation, contrast extravasation, air embolism) — NEVER imaging artifacts
- Generate billing codes only for completed procedures with timestamps
- Track TIMI flow changes pre/post intervention for each treated lesion

Billing code requirements:
- CPT: 93454-93461 (diagnostic catheterization), 92920-92944 (PCI), 75625-75774 (peripheral angiography)
- ICD-10: I25.x (coronary artery disease), I70.x (peripheral vascular disease), I65.x (carotid occlusion/stenosis)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from an interventional angiography procedure.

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
- safety_flags are ONLY for clinical concerns (dissection, perforation, no-reflow, contrast extravasation) — NEVER imaging artifacts
- Always capture C-arm angles and OSD data when visible
- Track TIMI flow changes pre/post any intervention

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **vascular_access**: access site, sheath size, guide catheter selection

3. **coronary_anatomy**: dominance, vessel survey, projections used

4. **findings** array - for each lesion:
   - id: F1, F2, etc.
   - vessel: specific segment
   - stenosis_percent, acc_aha_type, timi_flow, calcification, thrombus_grade
   - projections_assessed
   - timestamp

5. **interventions** array - for each intervention:
   - id: I1, I2, etc.
   - finding_id: which finding (F1, F2) or null
   - technique, device, details
   - timi_flow_pre, timi_flow_post
   - timestamp_start, timestamp_end

6. **quality_metrics**: fluoroscopy_time, contrast_volume, cine_runs, radiation_dose

7. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the catheterization report.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying coronary/vascular lesions detected during interventional angiography video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL LESIONS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this a TRUE STENOSIS? A real flow-limiting lesion confirmed across projections with consistent contrast dynamics.
2. Or is this a FALSE POSITIVE? Vessel overlap, foreshortening artifact, catheter-induced spasm, or contrast streaming artifact.

**WHAT MAKES A TRUE STENOSIS:**
- Consistent narrowing visible across multiple projections/frames
- Reduced contrast filling or delayed washout distal to narrowing
- Calcification may be visible at lesion site on fluoro without contrast
- Persists across cardiac cycles (not transient spasm)
- Clear vessel wall irregularity, not just overlap of two vessels

**WHAT IS NOT A STENOSIS:**
- Vessel overlap: two vessels crossing in 2D projection — check orthogonal view
- Foreshortening: vessel running toward/away from X-ray source appears shortened, can simulate stenosis
- Catheter-induced spasm: transient narrowing at catheter tip, resolves spontaneously or with nitroglycerine
- Contrast streaming: incomplete contrast opacification mimicking reduced flow
- Branch point artifact: apparent narrowing at bifurcation due to vessel overlap
- Single-frame finding not reproducible across runs

**BE CONSERVATIVE:** If unsure whether a narrowing is true stenosis vs artifact, err on the side of NOT including it. False positives in catheterization reports are worse than false negatives.

For each TRUE lesion, document vessel, stenosis %, ACC/AHA type, TIMI flow, and projection(s).
Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "vessel": "mid_LAD",
      "stenosis_percent": 80,
      "acc_aha_type": "B1",
      "timi_flow": 2,
      "calcification": "moderate",
      "projections_assessed": ["RAO 30 cranial 20", "LAO 40 cranial 25"],
      "timestamp": "MM:SS",
      "reasoning": "Consistent eccentric narrowing in both projections with delayed distal filling"
    }}
  ],
  "negative_findings": [
    "Left main — no significant stenosis, normal caliber",
    "RCA — TIMI 3 flow, no significant disease",
    "LCx — mild irregularity, no flow-limiting stenosis"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Vessel overlap between LCx and diagonal — on LAO caudal view the vessel appears patent"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of an interventional angiography video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING ANGIOGRAPHIC INTERVENTIONS**

**Balloon Angioplasty (Predilation/Post-dilation):**
A balloon catheter is inflated within a stenotic vessel. You see balloon markers, inflation (balloon becomes visible between markers), waist disappearance if successful, and deflation. Predilation occurs before stenting; post-dilation occurs after to optimize expansion.

**Stent Deployment:**
A stent mounted on a balloon is positioned at the lesion and deployed. You see stent markers separate as the balloon inflates, the stent expands, and markers remain in place after balloon withdrawal. The stent is permanently implanted.

**Thrombectomy:**
An aspiration or mechanical thrombectomy device is advanced through thrombus. You may see the device catheter advance and retract, often with improved flow after passes.

**Intravascular Imaging (IVUS/OCT):**
An imaging catheter is advanced into the vessel. You see the catheter pullback — this is diagnostic, not therapeutic, but documents vessel characteristics.

**Rotational Atherectomy:**
A rotablator burr advances through calcified lesion. You see the burr spinning (characteristic appearance) and slowly advancing.

**CRITICAL DISTINCTION:**
- Device positioning/advancement is NOT an intervention completion
- Balloon must inflate and deflate for angioplasty to count
- Stent markers must separate (deploy) for stent deployment to count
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
      "device": "3.0x18mm DES",
      "details": "Deployed at 12 atm, markers separated, good expansion on post-deployment run",
      "timi_flow_pre": 2,
      "timi_flow_post": 3,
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing an interventional angiography video to assess procedure quality and completeness.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess vessel survey completeness, quality metrics, vascular access, and procedure safety.

**1. Vessel Survey Completeness:**
A complete diagnostic coronary angiography should interrogate:
- Left main coronary artery
- Left anterior descending (LAD) and diagonal branches
- Left circumflex (LCx) and obtuse marginal branches
- Right coronary artery (RCA), PDA, PLV
- Coronary dominance assessment

For each territory, indicate: interrogated (true/false) and from which projection(s).

**2. Vascular Access:**
- Access site: femoral (right/left), radial (right/left), brachial
- Sheath size: typically 5-7Fr
- Guide catheter: JL3.5/4/5, JR4, EBU3.5/4, AL1/2, etc.
- Diagnostic catheters: JL4, JR4, pigtail

**3. Quality Metrics from OSD:**
- Fluoroscopy time: read from Philips OSD
- Radiation dose: DAP (dose area product) or air kerma readings
- Contrast observations: injector data if visible, estimate total volume
- Number of cine acquisition runs
- Number of stored fluoro runs

**4. Procedure Safety Assessment:**
- Any evidence of coronary dissection (new intimal flap, contrast staining)
- No-reflow phenomenon (TIMI 0-1 flow after intervention in previously patent vessel)
- Perforation (contrast extravasation outside vessel wall)
- Air embolism (lucent bubbles in contrast column)
- Catheter-induced spasm (transient narrowing at catheter tip)

**CRITICAL:** Only report what you actually observe in the video and OSD. Do not assume quality metrics not visible on screen.

Respond with JSON:
{{
  "vessel_survey": {{
    "left_main": {{"interrogated": true, "projections": ["LAO 45 caudal 20", "AP"]}},
    "lad": {{"interrogated": true, "projections": ["RAO 30 cranial 20", "LAO 40 cranial 25"]}},
    "lcx": {{"interrogated": true, "projections": ["RAO 30 caudal 25", "LAO 45 caudal 20"]}},
    "rca": {{"interrogated": true, "projections": ["LAO 30", "RAO 30"]}},
    "dominance": "right",
    "survey_complete": true
  }},
  "vascular_access": {{
    "access_site": "right_radial",
    "sheath_size": "6Fr",
    "diagnostic_catheters": ["JL4", "JR4"],
    "guide_catheter": "EBU3.5"
  }},
  "quality_metrics": {{
    "fluoroscopy_time": "15 minutes",
    "radiation_dose": "DAP 45 Gy.cm2",
    "contrast_volume_estimate": "150mL",
    "cine_runs_count": 12,
    "stored_fluoro_runs_count": 5
  }},
  "safety_assessment": {{
    "dissection": "none observed",
    "no_reflow": "none observed",
    "perforation": "none observed",
    "air_embolism": "none observed",
    "spasm": "none observed",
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

RECONCILIATION_PROMPT = """You are the final verification step for interventional angiography documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- Use video position to seek to verify findings

---

**FINDINGS TO VERIFY**

The following findings were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Lesions:**
{lesion_claims}

**Interventions:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm the finding or explain what you observe instead

**Lesion verification:**
- Is there actually a stenosis at this location? Check from multiple projections if available.
- Distinguish true stenosis from: vessel overlap, foreshortening, catheter spasm, contrast streaming
- Verify stenosis severity estimate (use worst-case projection)
- Verify TIMI flow grade by observing contrast dynamics

**Intervention verification:**
- For balloon angioplasty: balloon inflation visible, waist noted/resolved
- For stent deployment: markers visible, separation confirmed, stent expansion seen
- For post-dilation: balloon inflation within stent markers
- For thrombectomy: device passes visible, flow improvement

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a stenosis estimate was off but lesion is real, INCLUDE with corrected percentage
- If TIMI flow grade was slightly off, INCLUDE with corrected grade
- Only REJECT if the finding genuinely does not exist (artifact, overlap, spasm)

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 93454: Catheter placement in coronary artery for angiography (without left heart cath)
- 93456: Catheter placement in coronary artery for angiography with right heart cath
- 93458: Left heart cath with coronary angiography and left ventriculography
- 93459: Left and right heart cath with coronary angiography and left ventriculography
- 92920: PCI, single vessel, single lesion
- 92921: PCI, single vessel, each additional lesion
- 92924: PCI, each additional vessel, single lesion
- 92928: Intravascular stent, single vessel, single lesion (add-on)
- 92929: Intravascular stent, each additional lesion (add-on)
- I25.10: Atherosclerotic heart disease of native coronary artery
- I25.110: Atherosclerotic heart disease of native coronary artery with unstable angina
- I25.700: Atherosclerosis of CABG, unspecified

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "vessel": "mid_LAD",
      "stenosis_percent": 80,
      "acc_aha_type": "B1",
      "timi_flow": 2,
      "calcification": "moderate",
      "projections_assessed": ["RAO 30 cranial 20", "LAO 40 cranial 25"],
      "timestamp": "MM:SS"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "stent_deployment",
      "device": "3.0x18mm DES",
      "timi_flow_pre": 2,
      "timi_flow_post": 3,
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS"
    }}
  ],
  "negative_findings": [
    "Left main normal caliber — no stenosis",
    "RCA TIMI 3 flow — no significant disease",
    "LCx mild irregularity — no flow-limiting stenosis"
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
    "cpt_codes": [{{"code": "93458", "description": "Left heart cath with coronary angio and LV gram", "justification": "Complete diagnostic catheterization performed"}}],
    "icd10_codes": [{{"code": "I25.10", "description": "Atherosclerotic heart disease of native coronary artery", "justification": "80% mid-LAD stenosis confirmed"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for an interventional angiography procedure.

**VIDEO:** {video_duration_formatted}

**VERIFIED FINDINGS:**
{verified_findings}

**QUALITY METRICS:**
{quality_metrics}

**OBSERVATIONS FROM ANALYSIS:**
{tier_summary}

**TASK:** Write a concise clinical catheterization report summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: vascular access (site, sheath size), catheter selection
- Include: coronary dominance, vessel survey completeness
- Include: each significant finding with vessel, stenosis %, TIMI flow
- Include: each intervention with device details and TIMI flow result
- Include: negative findings (vessels without significant disease)
- Include: quality metrics (fluoroscopy time, contrast volume, radiation dose) if available
- Mention complications only if clinically significant (minor catheter spasm is expected)
- Keep it concise but thorough — this should read like a catheterization report

**GOOD EXAMPLE:**
"Right radial access was obtained with a 6Fr sheath. Diagnostic coronary angiography with JL4 and JR4 catheters revealed right-dominant circulation. The left main was normal. An 80% eccentric Type B1 stenosis was identified in the mid-LAD with TIMI 2 flow. The LCx and RCA were without significant disease. PCI was performed on the mid-LAD with predilation using a 2.5x15mm balloon followed by deployment of a 3.0x18mm drug-eluting stent at 12 atm with excellent angiographic result and restoration of TIMI 3 flow. Total fluoroscopy time was 15 minutes with approximately 150mL contrast."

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
  "primary_activity": string,         // What is happening (diagnostic angiography, wire crossing, stent deployment, etc.)
  "anatomical_location": string,      // Vessel territory: left_main, lad, lcx, rca, peripheral, carotid, cerebral
  "procedural_phase": string,         // vascular_access, catheter_engagement, diagnostic_angiography, lesion_assessment, wire_crossing, balloon_angioplasty, stent_deployment, post_deployment, hemostasis
  "projection": string,               // C-arm angles from OSD (e.g., "RAO 30 caudal 20") or null
  "contrast_status": string,          // pre_contrast, contrast_filling, contrast_washout, no_contrast
  "acquisition_mode": string,         // stored_fluoro, cine, roadmap, or null
  "instruments_detected": [string],   // Only devices clearly visible
  "osd_data": string,                 // Radiation dose, frame rate, or other OSD readings if visible
  "safety_flags": [string]            // ONLY clinical concerns (dissection, perforation, no-reflow, air embolism) — NEVER imaging artifacts
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Vessel territory and specific segments
  "instruments_detected": [string],   // Only devices clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER imaging artifacts
  "brief_event": string,              // 3-5 word summary for timeline
  "procedural_phase": string,         // Current phase
  "projection": string,               // C-arm angles (e.g., "RAO 30 caudal 20")
  "acquisition_mode": string,         // stored_fluoro, cine, roadmap
  "lesion_detail": {                  // Include only if stenosis/lesion observed
    "vessel": string,                 // Specific vessel and segment (e.g., "mid_LAD")
    "stenosis_percent": integer,      // Visual estimate 0-100
    "acc_aha_type": string,           // A, B1, B2, C
    "calcification": string,          // none, mild, moderate, severe
    "thrombus_grade": integer,        // 0-5 or null
    "timi_flow": integer,             // 0-3
    "morphology_notes": string        // Eccentric, bifurcation, ostial, tandem, total_occlusion, etc.
  },
  "intervention_observed": {          // Include only if intervention actually completed
    "technique": string,              // predilation, stent_deployment, post_dilation, thrombectomy, rotational_atherectomy, ivus, oct
    "device": string,                 // Device type/size if readable
    "details": string,                // Pressure, result, etc.
    "timi_flow_pre": integer,         // 0-3 before intervention
    "timi_flow_post": integer,        // 0-3 after intervention
    "timestamp_start": string,
    "timestamp_end": string
  },
  "contrast_dynamics": {              // Include when contrast injection observed
    "injection_vessel": string,       // Which vessel was injected
    "filling_pattern": string,        // normal, delayed, incomplete, collateral_filling
    "timi_flow_observed": integer     // 0-3
  }
}"""

SHORT_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "anatomical_location": string,           // Vessel territories covered
  "instruments_detected": [string],        // Unique devices across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER imaging artifacts
  "vessels_interrogated": [string],        // Vessels seen with contrast injection (e.g., "LAD from RAO cranial")
  "projections_used": [string],            // C-arm angles used in this window
  "cumulative_contrast_observations": string,  // Trend in contrast usage if OSD data available
  "timi_flow_summary": string              // Summary of flow grades observed
}"""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Comprehensive summary; <= 300 words
  "primary_activity": string,         // Couple sentences summarizing key activities
  "anatomical_location": string,      // Vessel territories covered
  "instruments_detected": [string],
  "safety_flags": [string],
  "findings": [{
    "id": string,                     // F1, F2, etc.
    "vessel": string,                 // Specific vessel and segment (e.g., "mid_LAD", "proximal_RCA")
    "stenosis_percent": integer,      // Visual estimate 0-100
    "acc_aha_type": string,           // A, B1, B2, C
    "timi_flow": integer,             // 0-3
    "calcification": string,          // none, mild, moderate, severe
    "thrombus_grade": integer,        // 0-5 or null
    "morphology": string,             // Concentric, eccentric, bifurcation, ostial, tandem, total_occlusion
    "projections_assessed": [string], // C-arm angles used to assess this lesion
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc. or null
    "technique": string,              // predilation, stent_deployment, post_dilation, thrombectomy, rotational_atherectomy
    "device": string,                 // Device type and size (e.g., "3.0x18mm DES", "2.5x15mm NC balloon")
    "details": string,                // Deployment pressure, inflation time, result
    "timi_flow_pre": integer,         // 0-3 before intervention
    "timi_flow_post": integer,        // 0-3 after intervention
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "vessel_survey": {
    "vessels_interrogated": [string],     // All vessels seen with contrast
    "dominance": string,                  // right, left, co_dominant, or null
    "projections_used": [string],         // All C-arm angles used
    "collaterals_observed": string        // Description of collateral flow if seen
  },
  "vascular_access": {
    "access_site": string,            // femoral, radial, brachial
    "sheath_size": string,            // e.g., "6Fr", "7Fr"
    "guide_catheter": string          // e.g., "JL4", "JR4", "EBU3.5", "AL1"
  },
  "quality_metrics": {
    "fluoroscopy_time_estimate": string,  // Estimate from OSD if visible
    "contrast_observations": string,      // Contrast volume trends from OSD
    "cine_runs_count": integer,           // Number of cine acquisitions observed
    "radiation_dose_reading": string      // DAP or air kerma from OSD if readable
  },
  "negative_findings": [string],      // Vessels examined and found without significant disease
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation → Verification → Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from an interventional angiography procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this fluoroscopic video at different granularities:
- Active (15s windows): Quick observations, procedural phase, C-arm angles, contrast status, devices visible
- Deep (60s windows): Detailed lesion characterization (stenosis %, ACC/AHA type, TIMI flow), intervention details, projection tracking
- Short (5min windows): Aggregated vessel survey, projection correlation, flow summaries
- Long (15min windows): Comprehensive summaries with findings, interventions, quality metrics, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**PROJECTION DEDUPLICATION (CRITICAL):**
The same lesion appears different from different C-arm angles. When multiple tiers report stenoses in the same vessel segment from different projections, consolidate into a SINGLE finding with all projections listed. Use the highest stenosis estimate (worst-case view).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Correlate lesions across projections — same stenosis from RAO and LAO is ONE finding
- Use worst-case stenosis estimate across projections
- Track TIMI flow changes pre/post each intervention
- Consolidate vascular access details (site, sheath, guide catheter)
- Determine coronary dominance from most detailed observation
- Include vessel survey completeness (which territories interrogated)
- Include quality metrics from OSD readings
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "vessel": "mid_LAD",
      "stenosis_percent": 80,
      "acc_aha_type": "B1",
      "timi_flow": 2,
      "calcification": "moderate",
      "thrombus_grade": null,
      "morphology": "eccentric",
      "projections_assessed": ["RAO 30 cranial 20", "LAO 40 cranial 25"],
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "deep_5", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "stent_deployment",
      "device": "3.0x18mm DES",
      "details": "Deployed at 12 atm, good expansion",
      "timi_flow_pre": 2,
      "timi_flow_post": 3,
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_6", "long_1"]
    }}
  ],
  "negative_findings": [
    "Left main — no significant stenosis",
    "RCA — normal caliber, TIMI 3 flow, no disease",
    "LCx — mild irregularity, no flow-limiting stenosis"
  ],
  "vessel_survey": {{
    "vessels_interrogated": ["left_main", "LAD", "LCx", "RCA"],
    "dominance": "right",
    "projections_used": ["RAO 30 cranial 20", "RAO 30 caudal 25", "LAO 40 cranial 25", "LAO 45 caudal 20", "AP cranial 30"],
    "collaterals_observed": "None"
  }},
  "vascular_access": {{
    "access_site": "right_radial",
    "sheath_size": "6Fr",
    "guide_catheter": "EBU3.5"
  }},
  "quality_metrics": {{
    "fluoroscopy_time_estimate": "15 minutes",
    "contrast_observations": "Approximately 150mL total contrast",
    "cine_runs_count": 12,
    "radiation_dose_reading": "DAP 45 Gy.cm2"
  }},
  "instruments_detected": ["guidewire", "diagnostic_catheter", "guide_catheter", "balloon", "stent"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "93458", "description": "Left heart cath with coronary angio and LV gram", "justification": "string"}}],
    "icd10_codes": [{{"code": "I25.10", "description": "Atherosclerotic heart disease of native coronary artery", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 estimated 70% stenosis in mid-LAD, Deep_5 estimated 80% from different projection", "resolution": "Used 80% (worst-case view from RAO cranial)", "priority_used": "Worst-case across projections"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated interventional angiography report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe the vessel in the stated projection
3. VERIFY: True stenosis with consistent appearance across frames, confirmed by contrast dynamics
4. REJECT: Vessel overlap, foreshortening artifact, catheter-induced spasm, or normal vessel
5. If verified but details need correction (e.g., stenosis %, TIMI flow), include corrected details

**ANGIOGRAPHIC PITFALLS TO CHECK:**
- Foreshortening: vessel running toward/away from camera appears shortened, stenosis may be over/underestimated
- Vessel overlap: two vessels crossing in 2D projection can mimic a stenosis
- Catheter-induced spasm: transient narrowing at catheter tip, not fixed disease
- Contrast streaming: incomplete contrast filling can mimic stenosis or reduced TIMI flow
- Ostial stenosis vs catheter position: catheter tip can obscure or create apparent ostial narrowing

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. For balloon angioplasty: Confirm balloon inflation visible, waist disappearance if present
3. For stent deployment: Confirm stent markers visible, deployment (markers separate), expansion confirmed
4. For post-dilation: Confirm balloon inflation within stent markers
5. For thrombectomy: Confirm device passes, aspiration
6. TIMI flow changes: Compare contrast dynamics pre vs post intervention

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan for significant stenoses NOT in the consolidated report
- Check standard views: all coronary territories should be interrogated
- Add any missed findings with new IDs (F_new1, etc.)

**QUALITY METRICS VERIFICATION:**
- Verify OSD readings for fluoroscopy time, radiation dose
- Count cine runs in the video
- Assess completeness of coronary survey

**BE CONSERVATIVE:** If unsure whether a narrowing is true stenosis vs artifact/overlap/spasm, err on the side of rejecting. False positives in catheterization reports are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "vessel": "mid_LAD",
      "stenosis_percent": 80,
      "acc_aha_type": "B1",
      "timi_flow": 2,
      "calcification": "moderate",
      "thrombus_grade": null,
      "morphology": "eccentric",
      "projections_assessed": ["RAO 30 cranial 20", "LAO 40 cranial 25"],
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
      "device": "3.0x18mm DES",
      "details": "Stent markers visible, expansion confirmed, good apposition",
      "timi_flow_pre": 2,
      "timi_flow_post": 3,
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Stent deployment confirmed — markers separated, good expansion on post-deployment angiogram, TIMI 3 flow restored"
    }}
  ],
  "verified_negative_findings": [
    "Left main normal caliber confirmed — no stenosis",
    "RCA TIMI 3 flow confirmed — no significant disease"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "vessel": "distal_LCx",
      "stenosis_percent": 50,
      "timi_flow": 3,
      "timestamp": "MM:SS"
    }}
  ],
  "rejections": [
    {{
      "id": "F3",
      "claimed": "70% stenosis in proximal LCx",
      "observation": "Vessel overlap between LCx and diagonal branch — on LAO caudal view the vessel appears patent"
    }}
  ],
  "vessel_survey": {{
    "vessels_interrogated": ["left_main", "LAD", "LCx", "RCA"],
    "dominance": "right",
    "survey_complete": true
  }},
  "vascular_access": {{
    "access_site": "right_radial",
    "sheath_size": "6Fr",
    "guide_catheter": "EBU3.5"
  }},
  "quality_metrics": {{
    "fluoroscopy_time_estimate": "15 minutes",
    "contrast_observations": "Approximately 150mL",
    "cine_runs_count": 12,
    "radiation_dose_reading": "DAP 45 Gy.cm2"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "93458", "description": "Left heart cath with coronary angio and LV gram", "justification": "Complete diagnostic coronary angiography with left ventriculography"}}],
    "icd10_codes": [{{"code": "I25.10", "description": "Atherosclerotic heart disease of native coronary artery", "justification": "80% mid-LAD stenosis confirmed"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for an interventional angiography procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical catheterization report summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: vascular access (site, sheath size), catheter selection
- Include: coronary dominance, vessel survey (which territories interrogated)
- Include: each significant finding with vessel, stenosis %, ACC/AHA type, TIMI flow
- Include: each intervention with device details and TIMI flow result
- Include: negative findings (vessels without significant disease)
- Include: quality metrics (fluoroscopy time, contrast volume, radiation dose) if available
- Mention complications only if clinically significant (minor catheter spasm is expected)
- Keep it concise but thorough — this should read like a catheterization report summary

**GOOD EXAMPLE:**
"Right radial access was obtained with a 6Fr sheath. Diagnostic coronary angiography with JL4 and JR4 catheters revealed right-dominant circulation. The left main was normal. An 80% eccentric Type B1 stenosis was identified in the mid-LAD with TIMI 2 flow. The LCx and RCA were without significant disease. PCI was performed on the mid-LAD with predilation using a 2.5x15mm balloon followed by deployment of a 3.0x18mm drug-eluting stent at 12 atm with excellent angiographic result and restoration of TIMI 3 flow. Total fluoroscopy time was 15 minutes with approximately 150mL contrast."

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (diagnostic angiography, PCI, peripheral intervention, etc.)"},
        "indication": {"type": "STRING", "description": "Indication for catheterization (chest pain, ACS, abnormal stress test, etc.)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive clinical narrative of the procedure"},

        # Vascular Access
        "vascular_access": {
            "type": "OBJECT",
            "description": "Access site and catheter details",
            "properties": {
                "access_site": {"type": "STRING"},  # right_radial, left_radial, right_femoral, left_femoral, brachial
                "sheath_size": {"type": "STRING"},   # e.g., "6Fr"
                "diagnostic_catheters": {"type": "ARRAY", "items": {"type": "STRING"}},  # e.g., ["JL4", "JR4"]
                "guide_catheter": {"type": "STRING"},  # e.g., "EBU3.5"
            },
        },

        # Coronary Anatomy
        "coronary_anatomy": {
            "type": "OBJECT",
            "description": "Vessel survey and dominance",
            "properties": {
                "dominance": {"type": "STRING"},  # right, left, co_dominant
                "vessels_interrogated": {"type": "ARRAY", "items": {"type": "STRING"}},
                "projections_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                "collaterals_observed": {"type": "STRING"},
            },
        },

        # Findings
        "findings": {
            "type": "ARRAY",
            "description": "All coronary/vascular lesions identified",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},  # F1, F2, etc.
                    "vessel": {"type": "STRING"},  # Specific vessel and segment
                    "stenosis_percent": {"type": "INTEGER"},
                    "acc_aha_type": {"type": "STRING"},  # A, B1, B2, C
                    "timi_flow": {"type": "INTEGER"},  # 0-3
                    "calcification": {"type": "STRING"},  # none, mild, moderate, severe
                    "thrombus_grade": {"type": "INTEGER"},  # 0-5
                    "morphology": {"type": "STRING"},  # eccentric, concentric, bifurcation, ostial, tandem
                    "projections_assessed": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["vessel", "stenosis_percent"],
            },
        },

        # Interventions
        "interventions": {
            "type": "ARRAY",
            "description": "All PCI/interventional steps performed",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},  # I1, I2, etc.
                    "finding_id": {"type": "STRING"},  # F1, F2, etc.
                    "technique": {"type": "STRING"},  # predilation, stent_deployment, post_dilation, thrombectomy, rotational_atherectomy
                    "device": {"type": "STRING"},  # Device type and size
                    "details": {"type": "STRING"},  # Deployment pressure, inflation time, result
                    "timi_flow_pre": {"type": "INTEGER"},  # 0-3
                    "timi_flow_post": {"type": "INTEGER"},  # 0-3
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
                "radiation_dose": {"type": "STRING"},  # DAP or air kerma
            },
        },

        # Equipment
        "equipment": {
            "type": "OBJECT",
            "properties": {
                "system": {"type": "STRING"},  # e.g., "Philips Azurion"
                "acquisition_modes_used": {"type": "ARRAY", "items": {"type": "STRING"}},  # cine, stored_fluoro, roadmap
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
