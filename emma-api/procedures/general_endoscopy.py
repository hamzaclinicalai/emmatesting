"""
General Flexible Endoscopy Procedure Configuration

Catch-all schema for ANY flexible endoscopy procedure:
- Upper GI: EGD (esophagogastroduodenoscopy)
- Lower GI: colonoscopy, sigmoidoscopy
- Airway: bronchoscopy, laryngoscopy
- Urinary: cystoscopy, ureteroscopy
- Hepatobiliary: ERCP, cholangioscopy
- Small bowel: enteroscopy, capsule review

This is intentionally procedure-agnostic. It knows about endoscopic
visualization, mucosal assessment, luminal anatomy, common instruments,
and common interventions — but does NOT include procedure-specific scoring
systems (BBPS, Paris, NICE, JNET) or procedure-specific anatomy labels
(colon segments, cecum landmarks).

Use this for demos, unknown procedure types, or multi-scope procedures.
"""

PROCEDURE_NAME = "Flexible Endoscopy (General)"

PROCEDURE_CONTEXT = "[PROCEDURE: Flexible endoscopy]"

# ============================================================================
# Tier Prompts - Semantics-focused, procedure-agnostic
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live flexible endoscopy procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Anatomical region visible (e.g., esophagus, stomach, duodenum, colon, bronchus, bladder, larynx — describe what you see)
2. Current activity: scope navigation, mucosal inspection, biopsy, polypectomy, dilation, clipping, cautery, other intervention
3. Instruments visible in the field (biopsy forceps, snare, injection needle, hemoclip, cautery probe, balloon dilator, stent delivery system)
4. Mucosal appearance: color, texture, vascularity, any abnormalities (erythema, edema, ulceration, mass, polyp, stricture, bleeding)
5. OSD data: timestamp, scope model, imaging mode (white light, NBI, chromoendoscopy, i-scan, FICE, BLI, LCI)
6. Scope maneuvers: insertion, advancement, withdrawal, retroflexion, J-turn
7. Landmarks if visible (e.g., GEJ, pylorus, ampulla, vocal cords, carina, ureteral orifices — name what you recognize)

Note: Red-out (close wall contact), light reflections, motion blur, bubbles, fluid/mucus are NORMAL endoscopic artifacts — NOT safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing flexible endoscopy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Navigation:**
- Anatomical region: name the structure or organ visible (esophagus, gastric body, antrum, duodenum, colon, rectum, bronchus, trachea, bladder, ureter, larynx, etc.)
- Mucosal assessment: color (pink, pale, erythematous, dusky, hemorrhagic), texture (smooth, granular, nodular, villous, cobblestoned), vascularity (normal, engorged, obscured, ectatic)
- Scope position: approximate depth or anatomical landmark if identifiable
- Luminal characteristics: patency, caliber changes, strictures, compression

**Findings (if abnormality visible):**
- Description: polyp, mass, ulcer, erosion, erythematous patch, stricture, diverticulum, varix, foreign body, mucosal irregularity
- Morphology: sessile, pedunculated, flat, raised, depressed, circumferential — describe what you see without using classification systems
- Size estimate in mm (relative to open forceps ~7mm, closed forceps ~2.5mm, or snare if visible)
- Surface characteristics: smooth, irregular, friable, ulcerated, necrotic
- Number of lesions visible

**Interventions (only if clearly performed):**
- Biopsy: forceps grasping tissue — count each distinct bite as one sample
- Polypectomy: snare encircling and transecting a lesion
- Injection: needle injecting submucosa (lifting sign)
- Hemostasis: clip placement, cautery application, injection for bleeding
- Dilation: balloon inflation or bougie passage through stricture
- Stenting: stent deployment across stricture or defect
- Foreign body removal: grasping and extraction
- CRITICAL: Only document interventions you see COMPLETING, not instruments merely visible

**Imaging mode tracking:**
- White light (WLI), narrow-band imaging (NBI), chromoendoscopy (CE), i-scan, FICE, BLI, LCI, autofluorescence
- Note mode switches with OSD timestamps

**OSD Data:** Always read timestamp, scope model, imaging mode from on-screen display.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (active bleeding, perforation, aspiration risk, airway compromise) — NEVER video artifacts
- Red-out, reflections, motion blur, bubbles, fluid are normal endoscopy, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a flexible endoscopy procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Anatomical regions examined and direction of scope travel
- Mucosal condition across examined regions (normal vs abnormal areas)
- Findings observed (with locations and characteristics)
- Interventions that were clearly performed and completed
- Specimens obtained (biopsies, polypectomy specimens)
- Imaging mode usage and switches
- Running count of findings and interventions

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a flexible endoscopy procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** — assign IDs (F1, F2, ...), include:
   - Anatomical location (region and landmark proximity)
   - Morphological description (shape, surface, size in mm)
   - Mucosal characteristics (color, texture, friability)
   - OSD timestamps when first seen

2. **Interventions** — assign IDs (I1, I2, ...), include:
   - Technique (biopsy, snare polypectomy, injection, clip, cautery, dilation, stent)
   - Link to finding ID if targeting a specific lesion, or null for surveillance/random biopsies
   - Sample count for biopsies (each forceps bite = 1 sample)
   - Bleeding assessment (none, oozing, active)
   - Hemostasis method if applied
   - OSD timestamps start/end

3. **Exam coverage** — regions examined, landmarks identified, scope maneuvers (retroflexion, J-turn)

4. **Imaging modes** — track WLI, NBI, chromoendoscopy, other enhanced imaging usage with timestamps

5. **Equipment** — scope model, serial number, processor if visible on OSD

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (bleeding, perforation, aspiration) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps
- Describe anatomy generically — do not assume which organ system unless clearly visible

Billing code guidance (use what applies):
- Diagnostic endoscopy codes vary by organ (43235 EGD, 45378 colonoscopy, 31622 bronchoscopy, 52000 cystoscopy)
- Biopsy add-on codes vary by organ (43239 EGD biopsy, 45380 colonoscopy biopsy, 31625 bronchoscopy biopsy)
- Polypectomy codes vary by organ and technique
- ICD-10: K25-K28 (ulcers), K29 (gastritis), K63.5 (polyp of colon), D12.x (benign neoplasm), K22.x (esophageal), J38.x (laryngeal), etc.
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a flexible endoscopy examination.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Supporting observations are provided below for reference.

--- SUPPORTING OBSERVATIONS ---
{observation_context}
--- END OBSERVATIONS ---

**Instructions:**
1. Watch the complete video and generate a comprehensive summary
2. Use the observations as context to ensure completeness
3. Write a single cohesive narrative covering the entire procedure from start to end
4. Identify the procedure type from what you observe (EGD, colonoscopy, bronchoscopy, etc.)

**Critical accuracy requirements:**
- Only document interventions you can see being performed in the video
- Do not infer procedures from context — document what is visible
- safety_flags are ONLY for clinical concerns (bleeding, perforation, aspiration) — NEVER video quality issues
- Always capture timestamps from OSD when visible

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure, including procedure type identified

2. **exam_coverage**:
   - procedure_type: identified from video (EGD, colonoscopy, bronchoscopy, cystoscopy, ERCP, etc.)
   - regions_examined: array of anatomical regions traversed
   - landmarks_seen: array of landmarks identified with timestamps
   - exam_completeness: description of how complete the examination was
   - retroflexion_performed: boolean (if applicable)
   - mucosal_quality: overall assessment of visualization quality

3. **findings** array — for each finding:
   - id: F1, F2, etc.
   - location: anatomical region and specific site
   - description: morphological description (shape, surface, color, size_mm)
   - clinical_significance: benign-appearing, suspicious, indeterminate
   - timestamp_first_seen: from OSD

4. **interventions** array — for each intervention:
   - id: I1, I2, etc.
   - finding_id: which finding (F1, F2, etc.) or null for surveillance biopsy
   - technique: type (biopsy, snare_polypectomy, injection, clip, cautery, dilation, stent, foreign_body_removal)
   - samples_count: for biopsy, number of tissue samples taken
   - bleeding_severity: none/oozing/active
   - hemostasis_method: clip/cautery/injection/none
   - timestamp_start and timestamp_end: from OSD

5. **equipment**:
   - scope: model and serial from OSD
   - imaging_modes_used: array of modes observed
   - mode_switches: array with timestamps

6. **timeline**:
   - procedure_start, procedure_end: from OSD timestamps
   - landmarks: array with name, timestamp, phase (insertion/withdrawal)
   - key_events: array of notable moments with timestamps

7. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying lesion/finding detections from a flexible endoscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this a TRUE FINDING? A real mucosal abnormality — polyp, ulcer, mass, stricture, inflammation, varix, lesion
2. Or is this a FALSE POSITIVE? Artifact, debris, mucus, bubbles, stool, normal fold, light reflection

**WHAT MAKES A TRUE FINDING:**
- Has a visible mucosal base or arises from the wall
- Distinct morphology: raised, depressed, ulcerated, discolored relative to surrounding mucosa
- Persists across multiple frames/angles (not transient)
- Surface pattern distinguishable from surrounding normal mucosa
- Consistent appearance when washing/suctioning applied

**WHAT IS NOT A TRUE FINDING:**
- Bubbles, foam, or mucus on the mucosal surface — these move or wash away
- Stool or debris — no tissue attachment, often amorphous
- Normal mucosal folds seen tangentially — can mimic raised lesions
- Light reflections or red-out artifacts
- Transient appearances that don't persist across frames
- Material that shifts with scope movement or irrigation

**BE CONSERVATIVE:** If unsure whether something is a true finding vs artifact/debris, err on the side of NOT including it. False positives are worse than false negatives for documentation accuracy.

For each TRUE finding, document morphology, size, location, and OSD timestamp.
Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "location": "anatomical region and site",
      "description": "morphological description",
      "size_mm": 5,
      "timestamp_first_seen": "HH:MM:SS",
      "reasoning": "Why this is a true finding — what visual evidence confirms it"
    }}
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Mucus pooling on normal mucosa, no tissue abnormality"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a flexible endoscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING ENDOSCOPIC INTERVENTIONS**

**Biopsy (tissue sampling):**
Forceps (round-tipped or spiked) grasp a small piece of tissue and withdraw it. The tissue is sampled, not entirely removed. Count each distinct grasping action as one sample.
- Targeted biopsy: forceps sample FROM a visible abnormality (polyp, ulcer, mass) — set finding_id to that finding
- Surveillance/random biopsy: forceps sample normal-appearing mucosa — set finding_id to null

**Polypectomy (lesion removal):**
A snare encircles a polyp or lesion, closes, and transects it. Afterward the lesion is gone and a mucosal defect may be visible. Always targets a specific finding.

**Injection:**
A needle is advanced through the scope channel, punctures the mucosa, and fluid is injected (visible lifting of the mucosa). Often precedes polypectomy (submucosal injection).

**Hemostasis (bleeding control):**
- Hemoclip: a metallic clip is deployed onto bleeding tissue or a vessel
- Cautery: thermal energy applied via probe or snare tip to coagulate
- Injection: epinephrine or other agent injected to tamponade bleeding

**Dilation:**
A balloon is inflated within a stricture (visible expansion) or a bougie is passed through a narrowing.

**Stenting:**
A stent delivery system is advanced, positioned, and the stent is deployed across a stricture or defect.

**CRITICAL DISTINCTION:**
- An instrument appearing in the field is NOT the same as an intervention being performed
- You must witness the intervention actually COMPLETE to document it
- Forceps visible ≠ biopsy taken; snare visible ≠ polypectomy performed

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
      "finding_id": "F1 or null for surveillance biopsy",
      "technique": "biopsy|snare_polypectomy|injection|clip|cautery|dilation|stent|foreign_body_removal",
      "biopsy_type": "targeted|surveillance|null",
      "samples_count": null,
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "bleeding_severity": "none|oozing|active",
      "hemostasis_method": "clip|cautery|injection|none",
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
}}

Note: For biopsies, set biopsy_type to "targeted" if forceps sampled FROM a visible lesion, or "surveillance" if forceps sampled normal-appearing mucosa. Set finding_id=null for surveillance biopsies."""

MULTIPASS_QUALITY_PROMPT = """You are analyzing a flexible endoscopy video to assess procedure quality and exam completeness.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE LANDMARKS:**
{tier_landmark_summary}

**Your ONLY task:** Assess exam completeness, visualization quality, and procedure timeline.

**1. Procedure Identification:**
- Identify the procedure type from visual evidence (EGD, colonoscopy, bronchoscopy, cystoscopy, ERCP, etc.)
- Do NOT guess — only identify if the anatomy is clearly recognizable

**2. Exam Completeness — BE CONSERVATIVE:**
- regions_examined: list ONLY anatomical regions you clearly see examined
- landmarks_seen: ONLY landmarks with clear visual evidence
- retroflexion_performed: ONLY if you see the scope retroflexing
- Do NOT assume regions were examined if you cannot see them in the video
- If tier analysis did not detect a landmark, it likely was not reached

**3. Visualization Quality:**
- Overall mucosal visualization: excellent, good, fair, poor
- Factors affecting visualization: blood, mucus, bubbles, debris, poor prep, secretions
- Were adequate views obtained of key anatomical areas?

**4. Timeline (from OSD timestamps):**
- Procedure start and end times from OSD
- Key landmarks with timestamps
- Duration of examination

**CRITICAL:** Do NOT hallucinate landmarks or regions. If you don't clearly see an anatomical structure, do not claim it was examined.

Respond with JSON:
{{
  "procedure_type": "EGD|colonoscopy|bronchoscopy|cystoscopy|ERCP|sigmoidoscopy|enteroscopy|laryngoscopy|other",
  "exam_coverage": {{
    "regions_examined": ["esophagus", "stomach", "duodenum"],
    "landmarks_seen": [
      {{"name": "GEJ", "timestamp": "HH:MM:SS"}},
      {{"name": "pylorus", "timestamp": "HH:MM:SS"}}
    ],
    "exam_completeness": "Complete to duodenum",
    "retroflexion_performed": false,
    "mucosal_quality": "Good — clear visualization throughout"
  }},
  "visualization_factors": {{
    "overall": "good",
    "limiting_factors": ["mild bubbling in gastric body"],
    "adequate_views": true
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS",
    "landmarks": [
      {{"name": "GEJ", "timestamp": "HH:MM:SS", "phase": "insertion"}}
    ]
  }},
  "equipment": {{
    "scope": {{"model": "GIF-H290", "serial": "1234567"}},
    "imaging_modes_used": ["WLI", "NBI"]
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt - Focused verification of findings & interventions
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for flexible endoscopy documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- OSD time (e.g., "09:41:28") = wall-clock time displayed on medical equipment
- Use video position to seek; read OSD for documentation timestamps

---

**FINDINGS TO VERIFY**

The following findings were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Findings/Lesions:**
{lesion_claims}

**Interventions:**
{intervention_claims}

---

**VERIFICATION APPROACH**

For each finding:
1. Seek to the video position
2. Observe what is present
3. Either confirm the finding or explain what you observe instead

**Finding verification:** Is there a true mucosal abnormality at this location? Or is it artifact/debris/normal variant?
- True finding: arises from or involves the mucosal wall, persists across frames, has distinct morphology
- Not a finding: bubbles, mucus, debris, stool, normal folds, light artifacts

**Intervention verification:** Do you observe the intervention being performed?
- For biopsy: forceps grasp tissue and withdraw (count each distinct grasping action as one sample)
- For polypectomy: snare encircles and transects tissue — use "snare_polypectomy" as technique
- For clipping: clip deployed onto tissue
- For cautery: thermal energy applied
- For dilation: balloon inflation or bougie passage
- For injection: needle puncture with visible mucosal lifting

**CRITICAL — Biopsy classification:**
- **Targeted biopsy**: Forceps bite INTO a visible abnormality — set finding_id to that finding
- **Surveillance biopsy**: Forceps bite normal-appearing mucosa (no abnormality at that exact spot) — set finding_id to null
- Do NOT associate a surveillance biopsy with a nearby finding just because one exists elsewhere

---

**CRITICAL: Account for every finding listed above.**

- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field correct?"**
- If an intervention was claimed at the wrong timestamp but you find it at a different time, INCLUDE it with the corrected timestamp
- If a finding's description was slightly off but the abnormality is real, INCLUDE with corrected details
- Only REJECT if the finding genuinely does not exist or the intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- Use the appropriate diagnostic and intervention codes for the identified procedure type
- Diagnostic endoscopy: 43235 (EGD), 45378 (colonoscopy), 31622 (bronchoscopy), 52000 (cystoscopy)
- Biopsy: 43239 (EGD), 45380 (colonoscopy), 31625 (bronchoscopy), 52204 (cystoscopy)
- Polypectomy: 43251 (EGD snare), 45385 (colonoscopy snare)
- ICD-10: code to the specific finding observed
- Only generate codes for VERIFIED findings and completed interventions

---

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "verified": true,
      "location": "anatomical region and site",
      "description": "morphological description",
      "size_mm": 5,
      "timestamp": "HH:MM:SS from OSD"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1 or null",
      "type": "biopsy|snare_polypectomy|injection|clip|cautery|dilation|stent",
      "biopsy_type": "targeted|surveillance|null",
      "samples_count": null,
      "bleeding": "none|oozing|active",
      "hemostasis_method": "clip|cautery|injection|none",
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
    "cpt_codes": [{{"code": "43235", "description": "...", "justification": "..."}}],
    "icd10_codes": [{{"code": "K29.70", "description": "...", "justification": "..."}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt - Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a flexible endoscopy procedure.

**VIDEO:** {video_duration_formatted}

**VERIFIED FINDINGS:**
{verified_findings}

**QUALITY METRICS:**
{quality_metrics}

**OBSERVATIONS FROM ANALYSIS:**
{tier_summary}

**TASK:** Write a concise clinical procedure summary (3-5 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: procedure type, extent of exam, visualization quality
- Include: finding count, locations, descriptions, interventions performed
- Be specific about techniques (e.g., "snare polypectomy" not just "removed")
- For biopsies, mention the number of samples and whether targeted or surveillance
- Mention complications only if clinically significant
- Keep it concise — clinicians don't want to read paragraphs

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"EGD with good visualization throughout. A 12mm sessile polyp was identified in the gastric antrum and removed by snare polypectomy without complication. Two targeted biopsies were taken from an erythematous patch in the gastric body, and two surveillance biopsies from normal-appearing duodenal mucosa. The esophagus, stomach, and duodenum were otherwise unremarkable. All specimens retrieved for histopathology."

**BAD EXAMPLE:**
"Procedure type: EGD. Visualization: good. Findings: 1 polyp in antrum, 12mm. Interventions: polypectomy x1, biopsy x4..."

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
  "primary_activity": string,      // What is happening (examination, intervention, navigation, etc.)
  "anatomical_region": string,     // Region visible (esophagus, stomach, colon, bronchus, bladder, etc.)
  "instruments_detected": [string], // Only instruments clearly visible
  "osd_timestamp": string,         // Timestamp from OSD (e.g., "12:34" or "00:12:34")
  "osd_imaging_mode": string,      // WLI, NBI, CE, i-scan, BLI, LCI, etc. from OSD
  "landmark_identified": string,   // Named landmark if visible (GEJ, pylorus, carina, etc.) or null
  "scope_maneuver": string,        // insertion, advancement, withdrawal, retroflexion, j_turn, or null
  "safety_flags": [string]         // ONLY clinical concerns (bleeding, perforation, aspiration) — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Detailed observation of this 60-second segment
  "primary_activity": string,      // Key activities observed
  "anatomical_region": string,     // Region visible (esophagus, stomach, colon, bronchus, bladder, etc.)
  "mucosal_assessment": string,    // Color, texture, vascularity, inflammation status
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],        // ONLY clinical concerns (bleeding, perforation, aspiration) — NEVER video quality
  "brief_event": string,           // 3-5 word summary (only if notable event occurred)
  "osd_data": {
    "timestamp_start": string,     // From OSD
    "timestamp_end": string,
    "scope_model": string,
    "imaging_mode": string         // WLI, NBI, CE, i-scan, BLI, LCI, etc.
  },
  "finding_observed": {            // Include only if abnormality visible
    "description": string,         // Morphological description (sessile polyp, flat ulcer, raised mass, etc.)
    "size_mm": integer,
    "surface": string,             // smooth, granular, irregular, friable, ulcerated
    "color": string                // Same as surrounding, erythematous, pale, discolored
  },
  "intervention_observed": {       // Include only if intervention actually completed
    "technique": string,           // biopsy, snare_polypectomy, injection, clip, cautery, dilation, stent
    "biopsy_type": string,         // targeted, surveillance, or null
    "samples_count": integer,      // For biopsy: number of tissue samples taken (count each bite)
    "bleeding_severity": string,   // none, oozing, active
    "hemostasis_method": string,   // clip, cautery, injection, none
    "timestamp_start": string,
    "timestamp_end": string
  },
  "landmark_identified": string    // Named anatomical landmark or null
}"""

SHORT_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Synthesized summary of 5-minute segment
  "primary_activity": string,      // Key activities
  "anatomical_region": string,     // Regions covered
  "mucosal_assessment": string,    // Overall mucosal condition in this segment
  "instruments_detected": [string], // Only instruments that were clearly used
  "safety_flags": [string],        // ONLY clinical concerns — NEVER video quality
  "findings_count": integer,       // Number of distinct findings in this segment
  "interventions_count": integer   // Number of completed interventions in this segment
}"""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Comprehensive segment summary
  "primary_activity": string,      // Key activities
  "anatomical_region": string,     // Regions covered
  "instruments_detected": [string], // Only instruments used in completed interventions
  "safety_flags": [string],        // ONLY clinical concerns (bleeding, perforation, aspiration)
  "findings": [{
    "id": string,                   // F1, F2, etc.
    "location": string,             // Anatomical region and specific site
    "description": string,          // Morphological description
    "size_mm": integer,
    "surface": string,              // smooth, granular, irregular, friable, ulcerated
    "clinical_significance": string, // benign_appearing, suspicious, indeterminate
    "timestamp": string             // from OSD
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null for surveillance biopsy
    "technique": string,            // biopsy, snare_polypectomy, injection, clip, cautery, dilation, stent
    "biopsy_type": string,          // targeted, surveillance, or null
    "samples_count": integer,       // For biopsy: number of tissue samples taken
    "bleeding_severity": string,    // none, oozing, active
    "hemostasis_method": string,    // clip, cautery, injection, none
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "landmarks_reached": [{"name": string, "timestamp": string}],
  "imaging_modes_used": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a flexible endoscopy procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, anatomical region, OSD data, imaging mode, landmarks
- Deep (60s windows): Detailed finding descriptions, intervention details, mucosal assessment
- Short (5min windows): Aggregated trends across segments, finding/intervention counts
- Long (15min windows): Comprehensive summaries with findings, interventions, landmarks, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Identify the procedure type from the anatomy observed
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Deduplicate findings: the same abnormality seen across multiple time windows is ONE finding
- Distinguish targeted biopsy (from a finding) vs surveillance biopsy (normal mucosa)
- Count biopsy samples accurately (each distinct forceps bite = 1 sample)
- Track all landmarks and imaging modes from Active/Deep tier OSD data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "procedure_type": "EGD|colonoscopy|bronchoscopy|cystoscopy|ERCP|sigmoidoscopy|other",
  "findings": [
    {{
      "id": "F1",
      "location": "anatomical region and site",
      "description": "morphological description (shape, surface, color, size)",
      "size_mm": 5,
      "clinical_significance": "benign_appearing|suspicious|indeterminate",
      "timestamp_first_seen": "HH:MM:SS",
      "tier_sources": ["deep_4", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "snare_polypectomy",
      "biopsy_type": null,
      "samples_count": null,
      "bleeding_severity": "none",
      "hemostasis_method": "none",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "exam_coverage": {{
    "regions_examined": ["esophagus", "stomach", "duodenum"],
    "landmarks_seen": ["GEJ", "pylorus", "ampulla"],
    "retroflexion_performed": false,
    "mucosal_quality": "Good visualization throughout"
  }},
  "equipment": {{
    "scope": {{"model": "GIF-H290", "serial": "1234567"}},
    "imaging_modes_used": ["WLI", "NBI"]
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS",
    "landmarks": [{{"name": "pylorus", "timestamp": "HH:MM:SS", "phase": "insertion"}}]
  }},
  "instruments_detected": ["forceps", "snare"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "43235", "description": "Diagnostic EGD", "justification": "string"}}],
    "icd10_codes": [{{"code": "K29.70", "description": "Gastritis, unspecified", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_2 reported 10mm polyp, Deep_3 reported 8mm at same location", "resolution": "Used 8mm from closer examination", "priority_used": "Deep_3 (closer view)"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated flexible endoscopy report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present at that location
3. VERIFY: True mucosal abnormality — arises from or involves the wall, distinct morphology, persists across frames
4. REJECT: Artifact, debris, mucus, bubbles, normal variant, light reflection
5. If verified but details need correction (e.g., size, description), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For biopsy: forceps must grasp tissue and withdraw — count each distinct bite
4. For polypectomy: snare must encircle, close, and transect tissue
5. For clipping: clip must deploy onto tissue
6. For dilation: balloon must inflate within stricture
7. Verify biopsy classification: targeted (from visible abnormality) vs surveillance (normal mucosa)

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**EXAM COVERAGE VERIFICATION:**
- Verify which anatomical regions were actually examined
- Verify landmarks actually seen in video
- Assess overall visualization quality

**BE CONSERVATIVE:** If unsure whether something is a true finding vs artifact/debris, err on the side of rejecting.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "location": "anatomical region and site",
      "description": "morphological description",
      "size_mm": 5,
      "clinical_significance": "benign_appearing",
      "timestamp_first_seen": "HH:MM:SS",
      "verification_note": "Sessile polyp with smooth surface confirmed at reported location"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "snare_polypectomy",
      "biopsy_type": null,
      "samples_count": null,
      "bleeding_severity": "none",
      "hemostasis_method": "none",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "verification_note": "Snare polypectomy confirmed — snare closed and transected tissue"
    }}
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "location": "anatomical region",
      "description": "morphological description",
      "size_mm": 3,
      "timestamp_first_seen": "HH:MM:SS"
    }}
  ],
  "rejections": [
    {{
      "id": "F3",
      "claimed": "what was claimed",
      "observation": "Mucus pooling on normal mucosa, no tissue abnormality visible"
    }}
  ],
  "exam_coverage": {{
    "procedure_type": "EGD",
    "regions_examined": ["esophagus", "stomach", "duodenum"],
    "landmarks_seen": ["GEJ", "pylorus"],
    "retroflexion_performed": false,
    "mucosal_quality": "Good"
  }},
  "equipment": {{
    "scope": {{"model": "GIF-H290", "serial": "1234567"}},
    "imaging_modes_used": ["WLI", "NBI"]
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS",
    "landmarks": []
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "43235", "description": "Diagnostic EGD", "justification": "Complete EGD performed"}}],
    "icd10_codes": [{{"code": "K29.70", "description": "Gastritis, unspecified", "justification": "Erythematous mucosa in gastric body"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a flexible endoscopy procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (3-5 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: procedure type, extent of exam, visualization quality
- Include findings by location, interventions performed, specimens obtained
- Be specific about techniques (e.g., "snare polypectomy" not just "removed")
- For biopsies, mention the number of samples and whether targeted or surveillance
- Mention complications only if clinically significant
- Include recommendations if appropriate (follow-up, pathology pending)
- Keep it concise — clinicians don't want to read paragraphs

**CRITICAL: Trust the verified findings data.** Do not infer or assume interventions not listed.
Do not contradict the structured data.

**GOOD EXAMPLE:**
"EGD with good visualization throughout. A 12mm sessile polyp was identified in the gastric antrum and removed by snare polypectomy without complication. Two targeted biopsies were taken from an erythematous patch in the gastric body, and two surveillance biopsies from normal-appearing duodenal mucosa. The esophagus, stomach, and duodenum were otherwise unremarkable. All specimens retrieved for histopathology."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# Procedure Summary Schema - Generic for any flexible endoscopy
# ============================================================================

PROCEDURE_SUMMARY_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "procedure_type": {"type": "STRING"},  # EGD, colonoscopy, bronchoscopy, cystoscopy, ERCP, etc.
        "indication": {"type": "STRING"},
        "procedure_summary": {"type": "STRING"},

        # Exam Coverage
        "exam_coverage": {
            "type": "OBJECT",
            "properties": {
                "regions_examined": {"type": "ARRAY", "items": {"type": "STRING"}},
                "landmarks_seen": {"type": "ARRAY", "items": {"type": "STRING"}},
                "exam_completeness": {"type": "STRING"},
                "retroflexion_performed": {"type": "BOOLEAN"},
                "mucosal_quality": {"type": "STRING"},  # Excellent/Good/Fair/Poor
            },
        },

        # Findings Array (procedure-agnostic)
        "findings": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},  # F1, F2, etc.
                    "location": {
                        "type": "OBJECT",
                        "properties": {
                            "region": {"type": "STRING"},  # Anatomical region (esophagus, stomach, colon, bronchus, etc.)
                            "site": {"type": "STRING"},  # Specific site within region
                            "distance_cm": {"type": "INTEGER"},  # From insertion point if visible
                        },
                    },
                    "description": {
                        "type": "OBJECT",
                        "properties": {
                            "morphology": {"type": "STRING"},  # sessile, pedunculated, flat, raised, depressed, ulcerated, circumferential
                            "size_mm": {"type": "INTEGER"},
                            "surface": {"type": "STRING"},  # smooth, granular, irregular, friable, ulcerated, necrotic
                            "color": {"type": "STRING"},  # same_as_surrounding, erythematous, pale, discolored, hemorrhagic
                        },
                    },
                    "clinical_significance": {"type": "STRING"},  # benign_appearing, suspicious, indeterminate
                    "imaging_modes_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "timestamp_first_seen": {"type": "STRING"},
                },
            },
        },

        # Interventions Array (procedure-agnostic)
        "interventions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},  # I1, I2, etc.
                    "finding_id": {"type": "STRING"},  # Links to finding F1, F2, or null
                    "technique": {
                        "type": "OBJECT",
                        "properties": {
                            "type": {"type": "STRING"},  # biopsy, snare_polypectomy, injection, clip, cautery, dilation, stent, foreign_body_removal
                            "submucosal_injection": {"type": "BOOLEAN"},
                            "injection_agent": {"type": "STRING"},  # saline, epinephrine, methylene_blue, etc.
                        },
                    },
                    "biopsy_type": {"type": "STRING"},  # targeted, surveillance, or null
                    "samples_count": {"type": "INTEGER"},  # For biopsy: number of tissue samples
                    "specimen": {
                        "type": "OBJECT",
                        "properties": {
                            "retrieved": {"type": "BOOLEAN"},
                            "sent_to_pathology": {"type": "BOOLEAN"},
                            "jar_label": {"type": "STRING"},
                        },
                    },
                    "bleeding_severity": {"type": "STRING"},  # none, oozing, active
                    "hemostasis_method": {"type": "STRING"},  # clip, cautery, injection, none
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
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
                        "serial": {"type": "STRING"},
                    },
                },
                "imaging_analytics": {
                    "type": "OBJECT",
                    "properties": {
                        "modes_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                        "mode_durations_seconds": {
                            "type": "OBJECT",
                            "properties": {
                                "WLI": {"type": "INTEGER"},
                                "NBI": {"type": "INTEGER"},
                                "CE": {"type": "INTEGER"},
                            },
                        },
                        "mode_switches": {
                            "type": "ARRAY",
                            "items": {
                                "type": "OBJECT",
                                "properties": {
                                    "timestamp": {"type": "STRING"},
                                    "from_mode": {"type": "STRING"},
                                    "to_mode": {"type": "STRING"},
                                    "context": {"type": "STRING"},
                                },
                            },
                        },
                    },
                },
                "features_observed": {"type": "ARRAY", "items": {"type": "STRING"}},  # zoom, near_focus, dual_focus
            },
        },

        # Procedure Timeline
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
                            "name": {"type": "STRING"},
                            "timestamp": {"type": "STRING"},
                            "phase": {"type": "STRING"},  # insertion, withdrawal
                        },
                    },
                },
                "key_events": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "event": {"type": "STRING"},
                            "timestamp": {"type": "STRING"},
                        },
                    },
                },
            },
        },

        "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},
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
        "exam_coverage",
        "findings",
        "interventions",
        "equipment",
        "timeline",
        "billing_codes",
    ],
}
