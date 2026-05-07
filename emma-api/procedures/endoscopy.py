"""
Endoscopic Procedure Configuration

Supports: EGD, colonoscopy, polypectomy, ERCP, EUS, etc.
Enhanced for colonoscopy with polypectomy/biopsy documentation.
"""

PROCEDURE_NAME = "Gastrointestinal Endoscopy"

PROCEDURE_CONTEXT = "[PROCEDURE: Endoscopy]"

# ============================================================================
# Tier Prompts - Semantics-focused, not prescriptive
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live endoscopic procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Anatomical location (segment: cecum, ascending, transverse, descending, sigmoid, rectum)
2. Current activity and any instruments visible
3. OSD text: timestamp, scope model, imaging mode
4. Landmarks if visible: cecum, appendiceal orifice, ileocecal valve, terminal ileum, flexures
5. BBPS score (0-3) for visible segment if colon mucosa seen

Note: Red-out, reflections, motion blur, bubbles are normal - not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing endoscopic video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Findings:**
- Segment: cecum, ascending, transverse, descending, sigmoid, rectum
- Lesions: Paris classification (0-Ip/Is/IIa/IIb/IIc/III, LST-G/NG), size in mm, surface pattern
- When NBI active: NICE type (1/2/3), JNET type (1/2A/2B/3)

**Interventions (only if clearly performed):**
- Technique types:
  * snare: snare device used to remove polyp (polypectomy) - do not distinguish hot vs cold
  * biopsy: forceps taking tissue SAMPLE for diagnosis (NOT removing a polyp)
  * cold_forceps_polypectomy: forceps removing a SMALL POLYP (diminutive, <5mm)
  * EMR, ESD: advanced resection techniques
- CRITICAL DISTINCTION: biopsy = sampling tissue; polypectomy = removing a lesion
- If forceps completely remove a small polyp, it's cold_forceps_polypectomy

**BIOPSY CLASSIFICATION (important):**
- Targeted biopsy: forceps sample FROM a visible polyp/lesion
- Surveillance biopsy: forceps sample normal-appearing mucosa (no polyp at that spot)
- Both are valid - surveillance biopsies have no associated lesion
- Count each distinct forceps bite as one sample (2 bites = 2 samples)
- Bleeding: note severity if present (none/oozing/active)
- Timestamps from OSD: start and end of intervention

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**OSD Data:** Always read timestamp, scope model, imaging mode from on-screen display.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (active bleeding, perforation) - NEVER video artifacts
- Red-out, reflections, motion blur are normal endoscopy, not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of an endoscopic procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Anatomical regions examined
- Findings observed (with locations and characteristics)
- Interventions that were clearly performed and completed
- Specimens obtained

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of an endoscopic procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Lesions** - assign IDs (L1, L2), include Paris/NICE/JNET classifications, timestamps
2. **Interventions** - assign IDs (I1, I2), link to lesion IDs, include hemostasis details
3. **Quality metrics** - BBPS scores observed, landmarks reached with timestamps
4. **Imaging modes** - track WLI/NBI usage and mode switches

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (bleeding, perforation) - NEVER video quality
- Generate billing codes only for completed procedures with timestamps"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from an endoscopic examination.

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
- Do not infer procedures from context - document what is visible
- safety_flags are ONLY for clinical concerns (bleeding, perforation) - NEVER video quality issues
- Always capture timestamps from OSD when visible

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **quality_metrics**:
   - bowel_prep: overall quality (Excellent/Good/Fair/Poor/Inadequate), BBPS scores (0-3) for right, transverse, left segments, and total (0-9)
   - exam_completeness: cecum_reached (boolean), landmarks_seen (array), retroflexion_performed (boolean)
   - withdrawal_time_seconds: integer estimate
   - total_polyp_count: integer

3. **lesions** array - for each lesion found:
   - id: L1, L2, etc.
   - location: segment (cecum/ascending/transverse/descending/sigmoid/rectum)
   - morphology: paris classification (0-Ip/Is/IIa/IIb/IIc/III), size_mm, size_reference
   - characterization: nice_type (Type 1/2/3 if NBI), jnet_type (1/2A/2B/3 if NBI), predicted_histology
   - timestamp_first_seen: from OSD

4. **interventions** array - for each intervention:
   - id: I1, I2, etc.
   - lesion_id: which lesion (L1, L2, etc.) or null for biopsy
   - technique: type (snare/biopsy/cold_forceps/EMR/ESD - do not distinguish hot vs cold snare), submucosal_injection (boolean)
   - samples_count: for biopsy, number of tissue samples taken
   - bleeding_severity: none/oozing/active
   - timestamp_start and timestamp_end: from OSD

5. **equipment**:
   - scope: model and serial from OSD
   - imaging_analytics: modes_used array, mode_switches with timestamps

6. **timeline**:
   - procedure_start, cecum_reached, withdrawal_start, procedure_end: all from OSD timestamps
   - landmarks: array with name, timestamp, phase (insertion/withdrawal)

7. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying lesion detections from a colonoscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL LESIONS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this a TRUE POLYP/LESION? Look for: mucosal tissue base, raised from wall, distinct borders
2. Or is this a FALSE POSITIVE? Stool, foam, debris, bubbles - these have no tissue base, often yellowish/bubbly

**WHAT MAKES A POLYP:**
- Has a visible mucosal tissue base attached to the colon wall
- Raised or flat mucosal abnormality with distinct borders
- Surface pattern visible (smooth, granular, villous)
- Persists across multiple frames/angles (not transient)

**WHAT IS NOT A POLYP:**
- Yellowish irregular masses with bubbles = usually stool/foam/exudate
- Material that moves freely or washes away = debris
- No clear tissue attachment to wall = not a lesion
- Large amorphous yellowish areas with no clear borders = likely stool, not a 25mm polyp
- Areas that only appear in one viewing angle and aren't re-examined = questionable

**BE CONSERVATIVE:** If unsure whether something is a true polyp vs artifact/stool, err on the side of NOT including it. False positives are worse than false negatives for documentation accuracy.

For each TRUE lesion, document Paris classification, size, and OSD timestamp.
Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "L1",
      "location": {{"segment": "descending"}},
      "morphology": {{"paris": "0-Is", "size_mm": 5}},
      "timestamp_first_seen": "09:41:28",
      "reasoning": "Sessile polyp with clear tissue base and granular surface"
    }}
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Yellowish mass was adherent stool, no tissue base"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a colonoscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**LESIONS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING INTERVENTIONS**

Colonoscopy interventions fall into two categories:

**Tissue Removal (Polypectomy)**
A visible polyp or lesion is completely excised. You see a snare encircle tissue, close, and transect it. Afterward, the polyp is gone and a mucosal defect remains. These always target a specific lesion. Use "snare" as the technique type (do not distinguish hot vs cold).

**Tissue Sampling (Biopsy)**
Forceps (often round-tipped) take small tissue samples for pathology analysis. The tissue is sampled, not removed entirely.

**CRITICAL DISTINCTION - Two types of biopsies:**
1. **Targeted biopsy**: Forceps sample FROM a visible polyp/lesion → lesion_id = the lesion ID
2. **Surveillance biopsy**: Forceps sample normal-appearing mucosa (no polyp visible at that spot) → lesion_id = null

**How to tell the difference:**
- If there's a visible polyp/lesion and forceps bite INTO it → targeted biopsy
- If the mucosa looks normal/healthy where forceps bite → surveillance biopsy
- Do NOT associate a surveillance biopsy with a nearby lesion just because one exists elsewhere

Biopsies are visually subtle - forceps briefly close on mucosa and withdraw. **Count each distinct grasping action as one sample** (if forceps bite twice, that's 2 samples).

---

**YOUR TASK**

For each tier detection above:
1. Seek to the video position indicated
2. Observe what actually occurs
3. Document your findings

If the tier detection is accurate, include it in your output with verified timestamps.
If the tier detection is inaccurate, explain what you observed instead.

**CRITICAL: Account for ALL tier detections - do not silently omit any.** If you cannot verify a detection, include it in unverified_detections with your observation.

---

Respond with JSON:
{{
  "interventions": [
    {{
      "id": "I1",
      "tier_detection_verified": true,
      "lesion_id": "L1 or null for surveillance biopsy",
      "technique": {{"type": "snare|biopsy|cold_forceps|EMR|ESD"}},
      "biopsy_type": "targeted|surveillance|null",
      "samples_count": null,
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "bleeding_severity": "none|oozing|active",
      "observation": "What you observed at this timestamp"
    }}
  ],
  "unverified_detections": [
    {{
      "tier_detection": "description from tier",
      "video_range": "MM:SS-MM:SS",
      "observation": "What you actually observed - why this detection could not be verified"
    }}
  ]
}}

Note: For biopsies, set biopsy_type to "targeted" if forceps sampled FROM a visible lesion, or "surveillance" if forceps sampled normal-appearing mucosa. Set lesion_id=null for surveillance biopsies."""

MULTIPASS_QUALITY_PROMPT = """You are analyzing an endoscopic colonoscopy video to assess procedure quality metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE LANDMARKS:**
{tier_landmark_summary}

**Your ONLY task:** Assess bowel preparation quality, exam completeness, and procedure timeline.

**1. Bowel Preparation (BBPS - Boston Bowel Preparation Scale):**
Score each segment 0-3:
- 0: Unprepared, solid stool, mucosa not seen
- 1: Portion of mucosa seen, residual stool/opaque liquid
- 2: Minor residual staining, small fragments, mucosa well seen
- 3: Entire mucosa clearly seen, no residual staining

**2. Exam Completeness - BE CONSERVATIVE:**
- cecum_reached: ONLY set true if you clearly see appendiceal orifice OR ileocecal valve
- Do NOT assume cecum was reached just because the video shows colon
- If tier analysis didn't detect cecum landmarks, cecum_reached should be false
- landmarks_seen: ONLY include landmarks you actually see with clear visual evidence
- retroflexion_performed: ONLY if you see the scope retroflexing in rectum

**3. Timeline (from OSD timestamps):**
- Procedure start and end times from OSD
- Only include landmarks you actually observe

**CRITICAL:** Do NOT hallucinate landmarks. If you don't clearly see appendiceal orifice or ileocecal valve, set cecum_reached: false and landmarks_seen: [].

Respond with JSON:
{{
  "quality_metrics": {{
    "bowel_prep": {{
      "overall": "Good",
      "bbps_right": 2,
      "bbps_transverse": 3,
      "bbps_left": 2,
      "bbps_total": 7
    }},
    "exam_completeness": {{
      "cecum_reached": false,
      "terminal_ileum_intubated": false,
      "landmarks_seen": [],
      "retroflexion_performed": false
    }},
    "withdrawal_time_seconds": 480
  }},
  "timeline": {{
    "procedure_start": "09:30:00",
    "cecum_reached": null,
    "withdrawal_start": "09:35:00",
    "procedure_end": "09:52:00",
    "landmarks": []
  }},
  "equipment": {{
    "scope": {{"model": "CF-H260AL", "serial": "2700625"}},
    "imaging_modes_used": ["WLI", "NBI"]
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt - Focused verification of lesions & interventions
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for colonoscopy documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- OSD time (e.g., "09:41:28") = wall-clock time displayed on medical equipment
- Use video position to seek; read OSD for documentation timestamps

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

**Lesion verification:** Is there a true mucosal abnormality (polyp, mass, flat lesion) at this location? Or is it artifact/debris?

**Intervention verification:** Do you observe the intervention being performed?
- For polypectomy (snare): snare encircles and transects tissue - use type "snare" (do not distinguish hot vs cold)
- For biopsy: forceps grasp tissue and withdraw (count each distinct grasping action as one sample)

**CRITICAL - Biopsy classification:**
- **Targeted biopsy**: Forceps bite INTO a visible polyp/lesion → set lesion_id to that lesion
- **Surveillance biopsy**: Forceps bite normal-appearing mucosa (no polyp at that exact spot) → set lesion_id to null
- Do NOT associate a surveillance biopsy with a nearby lesion - if the mucosa looks normal where forceps bite, it's surveillance

---

**CRITICAL: Account for every finding listed above.**

- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this intervention occur?" not "is every field correct?"**
- If a biopsy was claimed with lesion_id=null but you observe it was near a lesion, INCLUDE it with the corrected lesion_id
- If a polypectomy was claimed at the wrong timestamp but you find it at a different time, INCLUDE it with the corrected timestamp
- Only REJECT if the intervention genuinely did not occur (e.g., you see no forceps activity at all)

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 45378: Diagnostic colonoscopy (no intervention)
- 45380: Colonoscopy with biopsy (including surveillance biopsies from normal mucosa)
- 45385: Colonoscopy with snare polypectomy (tissue removal)
- K63.5: Polyp of colon
Note: Biopsies from normal-appearing mucosa (surveillance) still use 45380

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "L1",
      "verified": true,
      "segment": "descending",
      "paris": "0-Is",
      "size_mm": 5,
      "timestamp": "HH:MM:SS from OSD"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "lesion_id": "L1 or null",
      "type": "snare|biopsy|cold_forceps",
      "samples_count": null,
      "bleeding": "none|oozing|active",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "rejections": [
    {{
      "finding_id": "L3 or I4",
      "claimed": "what was claimed",
      "video_position": "MM:SS",
      "observation": "what you actually observed at this position"
    }}
  ],
  "billing_codes": {{
    "cpt_codes": [{{"code": "45385", "description": "...", "justification": "..."}}],
    "icd10_codes": [{{"code": "K63.5", "description": "...", "justification": "..."}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt - Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a colonoscopy procedure.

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
- Include: prep quality, extent of exam, lesion count/locations, interventions performed, outcome
- Be specific about techniques (e.g., "snare polypectomy" not just "removed")
- For biopsies, mention the number of samples if more than one was taken
- Mention complications only if clinically significant (routine post-polypectomy oozing is expected)
- Keep it concise - surgeons don't want to read paragraphs

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Colonoscopy with good bowel preparation (BBPS 7/9) and complete examination to the cecum. Three sessile polyps (4-8mm) were identified in the descending colon and removed by snare polypectomy. Two surveillance biopsies were taken from the descending colon mucosa and two targeted biopsies from a flat lesion in the sigmoid. All specimens were retrieved for histopathology without complication."

**BAD EXAMPLE:**
"Bowel preparation was Good (BBPS 7/9). Cecum was reached. 3 lesion(s) identified: - L1: 0-Is polyp in descending, 5mm..."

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
  "primary_activity": string,      // What is happening (examination, intervention, etc.)
  "anatomical_location": string,   // Segment: cecum, ascending, transverse, descending, sigmoid, rectum
  "instruments_detected": [string], // Only instruments clearly visible
  "osd_timestamp": string,         // Timestamp from OSD (e.g., "12:34" or "00:12:34")
  "osd_imaging_mode": string,      // WLI, NBI, etc. from OSD
  "landmark_identified": string,   // cecum, appendiceal_orifice, ileocecal_valve, etc. or null
  "safety_flags": [string]         // ONLY clinical concerns (bleeding, perforation) - NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Detailed observation of this 60-second segment
  "primary_activity": string,      // Key activities observed
  "anatomical_location": string,   // Segment: cecum, ascending, transverse, descending, sigmoid, rectum
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],        // ONLY clinical concerns (bleeding, perforation) - NEVER video quality
  "brief_event": string,           // 3-5 word summary (only if intervention completed)
  "osd_data": {
    "timestamp_start": string,     // From OSD
    "timestamp_end": string,
    "scope_model": string,
    "imaging_mode": string         // WLI, NBI, etc.
  },
  "lesion_observed": {             // Include only if polyp/lesion visible
    "paris": string,               // 0-Ip, 0-Is, 0-IIa, 0-IIb, 0-IIc, 0-III, LST-G, LST-NG
    "size_mm": integer,
    "nice_type": string,           // Type 1/2/3 (only if NBI mode)
    "jnet_type": string            // 1/2A/2B/3 (only if NBI mode)
  },
  "intervention_observed": {       // Include only if intervention actually completed
    "technique": string,           // snare, biopsy, cold_forceps, EMR, ESD (do not distinguish hot vs cold snare)
    "samples_count": integer,      // For biopsy: number of tissue samples taken (count each bite)
    "bleeding_severity": string,   // none, oozing, active
    "timestamp_start": string,
    "timestamp_end": string
  },
  "landmark_identified": string    // cecum, appendiceal_orifice, ileocecal_valve, etc.
}"""

SHORT_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Synthesized summary of 5-minute segment
  "primary_activity": string,      // Key activities
  "anatomical_location": string,   // Regions covered
  "instruments_detected": [string], // Only instruments that were clearly used
  "safety_flags": [string]         // ONLY clinical concerns - NEVER video quality
}"""

LONG_TERM_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,      // Comprehensive segment summary
  "primary_activity": string,      // Key activities
  "anatomical_location": string,   // Regions covered
  "instruments_detected": [string], // Only instruments used in completed interventions
  "safety_flags": [string],        // ONLY clinical concerns (bleeding, perforation)
  "lesions": [{
    "id": string,                   // L1, L2, etc.
    "segment": string,              // cecum, ascending, transverse, descending, sigmoid, rectum
    "paris": string,                // 0-Ip, 0-Is, 0-IIa, etc.
    "size_mm": integer,
    "nice_type": string,            // if NBI used
    "timestamp": string             // from OSD
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "lesion_id": string,            // L1, L2, etc. or null for biopsy
    "technique": string,            // snare, biopsy, cold_forceps (do not distinguish hot vs cold snare)
    "samples_count": integer,       // For biopsy: number of tissue samples taken
    "bleeding_severity": string,    // none, oozing, active
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "landmarks_reached": [{"name": string, "timestamp": string}],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation → Verification → Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from an endoscopic procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, anatomical location, OSD data, imaging mode
- Deep (60s windows): Detailed lesion characterization (Paris/NICE/JNET), intervention details, biopsy vs polypectomy
- Short (5min windows): Aggregated trends across segments
- Long (15min windows): Comprehensive summaries with lesions, interventions, landmarks, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign lesion IDs (L1, L2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each lesion/intervention (which tier(s) reported it)
- Use proper Paris classification (0-Ip/Is/IIa/IIb/IIc/III, LST-G/NG)
- Include NICE/JNET types when NBI was used
- Track segment-based anatomy (cecum, ascending, transverse, descending, sigmoid, rectum)
- Distinguish targeted biopsy (from a lesion) vs surveillance biopsy (normal mucosa)
- Count biopsy samples accurately (each distinct forceps bite = 1 sample)
- Include BBPS scores, landmarks, imaging modes from Active/Deep tier OSD data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "L1",
      "location": {{"segment": "descending"}},
      "morphology": {{"paris": "0-Is", "size_mm": 5}},
      "characterization": {{"nice_type": "Type 2", "jnet_type": null, "predicted_histology": "adenoma_LGD"}},
      "timestamp_first_seen": "HH:MM:SS",
      "tier_sources": ["deep_4", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "lesion_id": "L1",
      "technique": {{"type": "snare"}},
      "biopsy_type": null,
      "samples_count": null,
      "bleeding_severity": "none",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "quality_metrics": {{
    "bowel_prep": {{
      "overall": "Good",
      "bbps_right": 2,
      "bbps_transverse": 3,
      "bbps_left": 2,
      "bbps_total": 7
    }},
    "exam_completeness": {{
      "cecum_reached": true,
      "terminal_ileum_intubated": false,
      "landmarks_seen": ["appendiceal_orifice", "ileocecal_valve"],
      "retroflexion_performed": false
    }},
    "withdrawal_time_seconds": 480,
    "total_polyp_count": 3
  }},
  "equipment": {{
    "scope": {{"model": "CF-H260AL", "serial": "2700625"}},
    "imaging_modes_used": ["WLI", "NBI"]
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "cecum_reached": "HH:MM:SS",
    "withdrawal_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS",
    "landmarks": [{{"name": "cecum", "timestamp": "HH:MM:SS", "phase": "insertion"}}]
  }},
  "instruments_detected": ["snare", "forceps"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "45385", "description": "Colonoscopy with snare polypectomy", "justification": "string"}}],
    "icd10_codes": [{{"code": "K63.5", "description": "Polyp of colon", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_2 reported 8mm polyp, Deep_3 reported 5mm at same location", "resolution": "Used 5mm from closer NBI examination", "priority_used": "Deep_3 (closer view)"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated endoscopic procedure report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH lesion (L1, L2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present at that location
3. VERIFY: True mucosal abnormality with tissue base, distinct borders, persistent across frames
4. REJECT: Stool, foam, debris, bubbles - no tissue base, transient
5. If verified but details need correction (e.g., size, Paris classification), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For polypectomy: snare must encircle, close, and transect tissue
4. For biopsy: forceps must grasp tissue and withdraw - count each distinct bite
5. Verify biopsy classification: targeted (from visible lesion) vs surveillance (normal mucosa)

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant lesions NOT in the consolidated report
- Add any missed lesions with new IDs (L_new1, etc.)

**QUALITY METRICS VERIFICATION:**
- Verify BBPS scores by assessing mucosal visibility per segment
- Verify cecum reached ONLY if appendiceal orifice or ileocecal valve clearly seen
- Verify landmarks actually seen in video

**BE CONSERVATIVE:** If unsure whether something is a true polyp vs artifact/stool, err on the side of rejecting.

Respond with JSON:
{{
  "verified_lesions": [
    {{
      "id": "L1",
      "verified": true,
      "location": {{"segment": "descending"}},
      "morphology": {{"paris": "0-Is", "size_mm": 5}},
      "characterization": {{"nice_type": "Type 2", "jnet_type": null, "predicted_histology": "adenoma_LGD"}},
      "timestamp_first_seen": "HH:MM:SS",
      "verification_note": "Sessile polyp with clear tissue base and granular surface confirmed"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "lesion_id": "L1",
      "technique": {{"type": "snare"}},
      "biopsy_type": null,
      "samples_count": null,
      "bleeding_severity": "none",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
      "verification_note": "Snare polypectomy confirmed - snare closed and transected tissue"
    }}
  ],
  "missed_findings": [
    {{
      "id": "L_new1",
      "location": {{"segment": "sigmoid"}},
      "morphology": {{"paris": "0-IIa", "size_mm": 3}},
      "timestamp_first_seen": "HH:MM:SS"
    }}
  ],
  "rejections": [
    {{
      "id": "L3",
      "claimed": "what was claimed",
      "observation": "Yellowish mass was adherent stool, no tissue base visible"
    }}
  ],
  "quality_metrics": {{
    "bowel_prep": {{
      "overall": "Good",
      "bbps_right": 2,
      "bbps_transverse": 3,
      "bbps_left": 2,
      "bbps_total": 7
    }},
    "exam_completeness": {{
      "cecum_reached": true,
      "landmarks_seen": ["appendiceal_orifice"],
      "retroflexion_performed": false
    }},
    "withdrawal_time_seconds": 480,
    "total_polyp_count": 2
  }},
  "equipment": {{
    "scope": {{"model": "CF-H260AL", "serial": "2700625"}},
    "imaging_modes_used": ["WLI", "NBI"]
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "cecum_reached": "HH:MM:SS",
    "withdrawal_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS",
    "landmarks": []
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "45385", "description": "Colonoscopy with snare polypectomy", "justification": "Verified snare polypectomy of descending colon polyp"}}],
    "icd10_codes": [{{"code": "K63.5", "description": "Polyp of colon", "justification": "Polyp confirmed in descending colon"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for an endoscopic procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (3-5 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication (if known), sedation (if visible), prep quality (BBPS), extent of exam (cecum/TI reached)
- Include findings per segment, interventions performed, specimens obtained
- Be specific about techniques (e.g., "snare polypectomy" not just "removed")
- For biopsies, mention the number of samples and whether targeted or surveillance
- Mention complications only if clinically significant (routine post-polypectomy oozing is expected)
- Include recommendations if appropriate (follow-up interval, pathology pending)
- Keep it concise - surgeons don't want to read paragraphs

**CRITICAL: Trust the verified findings data.** Do not infer or assume interventions not listed.
Do not contradict the structured data.

**GOOD EXAMPLE:**
"Colonoscopy with good bowel preparation (BBPS 7/9) and complete examination to the cecum. Three sessile polyps (4-8mm) were identified in the descending colon and removed by snare polypectomy. Two surveillance biopsies were taken from the descending colon mucosa and two targeted biopsies from a flat lesion in the sigmoid. All specimens were retrieved for histopathology without complication."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# Procedure Summary Schema - Enhanced for polypectomy/biopsy documentation
# ============================================================================

PROCEDURE_SUMMARY_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "procedure_type": {"type": "STRING"},
        "indication": {"type": "STRING"},
        "extent_of_examination": {"type": "STRING"},
        "procedure_summary": {"type": "STRING"},

        # Quality Metrics (Hospital QA)
        "quality_metrics": {
            "type": "OBJECT",
            "properties": {
                "bowel_prep": {
                    "type": "OBJECT",
                    "properties": {
                        "overall": {"type": "STRING"},  # Excellent/Good/Fair/Poor/Inadequate
                        "bbps_right": {"type": "INTEGER"},  # 0-3
                        "bbps_transverse": {"type": "INTEGER"},  # 0-3
                        "bbps_left": {"type": "INTEGER"},  # 0-3
                        "bbps_total": {"type": "INTEGER"},  # 0-9
                    },
                },
                "exam_completeness": {
                    "type": "OBJECT",
                    "properties": {
                        "cecum_reached": {"type": "BOOLEAN"},
                        "cecal_photo_documentation": {"type": "BOOLEAN"},
                        "landmarks_seen": {"type": "ARRAY", "items": {"type": "STRING"}},
                        "retroflexion_performed": {"type": "BOOLEAN"},
                    },
                },
                "withdrawal_time_seconds": {"type": "INTEGER"},
                "total_polyp_count": {"type": "INTEGER"},
            },
        },

        # Enhanced Lesions Array (Surgeon Documentation)
        "lesions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},  # L1, L2, etc.
                    "location": {
                        "type": "OBJECT",
                        "properties": {
                            "segment": {"type": "STRING"},  # cecum, ascending, transverse, descending, sigmoid, rectum
                            "distance_cm": {"type": "INTEGER"},  # from anal verge if visible
                        },
                    },
                    "morphology": {
                        "type": "OBJECT",
                        "properties": {
                            "paris": {"type": "STRING"},  # 0-Ip, 0-Is, 0-IIa, 0-IIb, 0-IIc, 0-III, LST-G, LST-NG
                            "size_mm": {"type": "INTEGER"},
                            "size_reference": {"type": "STRING"},  # estimated, vs_open_snare, vs_closed_snare, vs_forceps
                        },
                    },
                    "characterization": {
                        "type": "OBJECT",
                        "properties": {
                            "surface_pattern": {"type": "STRING"},
                            "nice_type": {"type": "STRING"},  # Type 1, Type 2, Type 3 (when NBI used)
                            "jnet_type": {"type": "STRING"},  # 1, 2A, 2B, 3 (when NBI used)
                            "predicted_histology": {"type": "STRING"},  # hyperplastic, SSP, adenoma_LGD, adenoma_HGD, cancer
                        },
                    },
                    "imaging_modes_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "timestamp_first_seen": {"type": "STRING"},
                },
            },
        },

        # Enhanced Interventions Array (Links to Lesions)
        "interventions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},  # I1, I2
                    "lesion_id": {"type": "STRING"},  # Links to lesion L1, L2
                    "technique": {
                        "type": "OBJECT",
                        "properties": {
                            "type": {"type": "STRING"},  # snare, biopsy, cold_forceps, EMR, ESD
                            "submucosal_injection": {"type": "BOOLEAN"},
                            "injection_agent": {"type": "STRING"},  # saline, methylene_blue, etc.
                        },
                    },
                    "resection": {
                        "type": "OBJECT",
                        "properties": {
                            "method": {"type": "STRING"},  # en_bloc, piecemeal
                            "completeness": {"type": "STRING"},  # complete, incomplete, indeterminate
                            "margin_assessment": {"type": "STRING"},  # clear, close, involved, not_assessed
                        },
                    },
                    "specimen": {
                        "type": "OBJECT",
                        "properties": {
                            "retrieved": {"type": "BOOLEAN"},
                            "sent_to_pathology": {"type": "BOOLEAN"},
                            "jar_label": {"type": "STRING"},  # A, B, 1, 2, etc.
                        },
                    },
                    "samples_count": {"type": "INTEGER"},  # For biopsy: number of tissue samples taken
                    "bleeding_severity": {"type": "STRING"},  # none, oozing, active
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
            },
        },

        # Equipment Analytics (OEM Value)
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
                                    "context": {"type": "STRING"},  # lesion_characterization, routine_exam
                                },
                            },
                        },
                        "nbi_utilization_percent": {"type": "NUMBER"},
                    },
                },
                "features_observed": {"type": "ARRAY", "items": {"type": "STRING"}},  # zoom, dual_focus, near_focus
            },
        },

        # Procedure Timeline
        "timeline": {
            "type": "OBJECT",
            "properties": {
                "procedure_start": {"type": "STRING"},
                "cecum_reached": {"type": "STRING"},
                "withdrawal_start": {"type": "STRING"},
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
        "extent_of_examination",
        "procedure_summary",
        "quality_metrics",
        "lesions",
        "interventions",
        "equipment",
        "timeline",
        "billing_codes",
    ],
}
