"""
Ankle Arthroscopy Procedure Configuration

Supports: anterior ankle arthroscopy, posterior ankle arthroscopy (hindfoot endoscopy),
anterior/posterior impingement, osteochondral defects (OCD/OLT), loose body removal,
synovectomy, arthroscopic ankle fusion preparation, ligament assessment, subtalar arthroscopy.

Enhanced with:
- Ankle-specific anatomy (tibiotalar joint, talar dome zones, malleoli, gutters)
- Ligament classification (ATFL, CFL, PTFL, deltoid, syndesmosis)
- OCD/OLT staging: Berndt & Harty (I-IV), MRI-based staging
- Cartilage: Outerbridge (0-IV) on talar dome and tibial plafond
- Anterior impingement: Scranton & McDermott (I-IV)
- Posterior compartment awareness (os trigonum, FHL, Stieda process)
- Portal-specific neurovascular safety (SPN, saphenous, sural, tibial NV bundle)
- Small joint arthroscopy instrument awareness (2.7mm scope, small joint shaver)
- Negative findings documentation
- Standard of care verification
- Multi-pass synthesis and reconciliation pipeline
- 3-phase post-tier pipeline (Consolidation -> Verification -> Narrative)
"""

PROCEDURE_NAME = "Ankle Arthroscopy"

PROCEDURE_CONTEXT = "[PROCEDURE: Ankle arthroscopy]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live ankle arthroscopy.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Anatomical structures visible (talar dome, tibial plafond, malleoli, gutters, ligaments, synovium, tendons)
2. Whether each visible structure appears normal or abnormal
3. Current anatomical region (anterior tibiotalar, medial gutter, lateral gutter, posterior compartment, subtalar joint)
4. Instruments visible in the field (2.7mm scope, small joint shaver, probe, burr, grasper, microfracture awl)
5. Patient positioning/setup if visible (supine, prone, lateral, distraction strap/device, tourniquet)

Note: Fluid turbidity, light reflections, and scope repositioning are normal arthroscopic artifacts - not safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.
Note: Small joint working space means cartilage scuffing from instrument passage is common - distinguish from iatrogenic injury.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing ankle arthroscopy video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Structures:**
- Joint region: anterior tibiotalar, medial gutter, lateral gutter, posterior compartment, subtalar joint
- Structures visualized: talar dome (medial/central/lateral zones), tibial plafond, medial malleolus, lateral malleolus, synovium, ligaments, tendons
- Posterior compartment: os trigonum, Stieda process, FHL tendon, posterior capsule

**Pathology Classification (if abnormal):**
- Osteochondral defect (OCD/OLT): Berndt & Harty stage (I-IV):
  * Stage I: Subchondral compression/small area of compression
  * Stage II: Partially detached osteochondral fragment
  * Stage III: Completely detached but non-displaced fragment
  * Stage IV: Displaced fragment (loose body)
  Note: OCD most common posteromedial and anterolateral talar dome
- Cartilage: Outerbridge grade (0-IV) on talar dome and tibial plafond:
  * Grade 0: Normal
  * Grade I: Softening/swelling
  * Grade II: Partial-thickness fissuring/fragmentation (<50% depth)
  * Grade III: Fissuring/fragmentation (>50% depth, not to bone)
  * Grade IV: Exposed subchondral bone
- Anterior impingement: Scranton & McDermott classification (I-IV):
  * Grade I: Synovial impingement, <3mm spur
  * Grade II: Osteochondral reaction, >3mm spur
  * Grade III: Significant exostosis with or without fragmentation
  * Grade IV: Pantalar arthritic destruction
- Ligaments: ATFL (intact/partial tear/complete tear), CFL, PTFL, deltoid complex, syndesmosis (AITFL, PITFL, IOL, transverse ligament)
- Syndesmosis: arthroscopic stress testing for instability (>2mm widening abnormal)
- Posterior impingement: os trigonum (fused/unfused), Stieda process, FHL tenosynovitis
- Synovium: normal, hypertrophic, inflamed, impingement tissue (anterolateral soft tissue mass)
- Loose bodies: present or absent; if present: size, location, number, cartilaginous vs osseous

**Negative Findings (CRITICAL):**
- Explicitly document structures examined and found NORMAL
- Example: "Talar dome medial zone examined - cartilage intact, Outerbridge 0"
- Example: "ATFL visualized - intact, no laxity"
- Example: "No os trigonum identified in posterior compartment"

**Diagnostic vs Intervention:**
- Clearly distinguish diagnostic visualization from therapeutic intervention (debridement, microfracture, excision, osteophyte removal)
- Note when transition from diagnostic to intervention phase occurs

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Portal Awareness:**
Note which portal approach is being used if determinable (AM, AL, PL, PM, accessory)

**Important:**
- safety_flags = clinical concerns ONLY (neurovascular injury, excessive bleeding, tendon injury, iatrogenic cartilage damage) - NEVER video artifacts
- Fluid turbidity, scope cleaning, repositioning are normal arthroscopy, not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of an ankle arthroscopy.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Anatomical regions examined so far (anterior, medial gutter, lateral gutter, posterior, subtalar)
- Structures visualized in each region
- Findings observed (with locations, grades, and classifications)
- Interventions that were clearly performed and completed
- Running list of negative findings (structures examined and found normal)

**Region Completeness Tracking:**
Track which regions have been systematically examined:
- Anterior tibiotalar joint (talar dome, tibial plafond, anterior capsule)
- Medial gutter (medial malleolus, deltoid ligament, medial talar dome)
- Lateral gutter (lateral malleolus, lateral ligaments, lateral talar dome)
- Central talar dome (medial, central, lateral zones)
- Posterior compartment (os trigonum area, FHL, posterior capsule) — if posterior approach used
- Subtalar joint (posterior facet) — if subtalar arthroscopy performed

**Cumulative Negative Findings:**
Maintain a running list across segments of structures confirmed normal.

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of an ankle arthroscopy.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** - assign IDs (F1, F2), include pathology classification:
   - OCD/OLT: Berndt & Harty stage, talar dome zone (medial/central/lateral), size estimate
   - Cartilage: Outerbridge grade on talar dome and tibial plafond
   - Impingement: Scranton & McDermott grade, bony vs soft tissue
   - Ligaments: integrity status (ATFL, CFL, deltoid, syndesmosis)
   - Posterior: os trigonum, FHL status
   - Include timestamps for each finding
2. **Interventions** - assign IDs (I1, I2), link to finding IDs, include technique details:
   - Debridement (soft tissue, cartilage, osteophyte)
   - Microfracture (awl technique, number of holes, spacing)
   - OCD treatment (debridement, drilling, OATS)
   - Os trigonum excision
   - FHL release
   - Loose body removal
   - Synovectomy
   - Osteophyte removal (anterior/posterior)
   - Arthrodesis surface preparation
3. **Negative Findings** - explicitly list all structures examined and found normal
4. **Region Completeness** - which regions have been systematically inspected

**Standard of Care Documentation:**
- Confirm whether diagnostic arthroscopy was performed before intervention
- Track whether relevant ankle regions have been inspected
- Note if all identified pathology has been addressed

**Positioning & Setup:**
- Patient position (supine for anterior, prone/lateral for posterior)
- Distraction method (noninvasive strap, invasive distractor, or none)
- Tourniquet status if visible

**Perioperative Estimates:**
- Tourniquet time estimation from procedure timestamps
- EBL estimation from visual assessment of fluid clarity

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (neurovascular injury, tendon injury, iatrogenic cartilage damage, bleeding) - NEVER video quality
- Generate billing codes only for completed procedures with timestamps
- Include negative findings - what was examined and found normal is as important as pathology

Billing code requirements:
- Generate ICD-10 and CPT codes only for procedures with sufficient documentary support
- Use ankle arthroscopy CPT codes:
  * 29891: Ankle arthroscopy, surgical
  * 29892: Arthrodesis
  * 29894: Removal loose body
  * 29895: Synovectomy
  * 29897: Debridement, limited
  * 29898: Debridement, extensive
  * 29899: Ankle arthroscopy with microfracture/OCD treatment
- ICD-10: M24.17 (loose body ankle), M93.27 (OCD talus), M77.3 (calcaneal spur), M25.57 (ankle pain), M19.07 (ankle OA), M87.07 (AVN talus)
- Each code's justification should cite specific observations
- Prefer conservative coding when evidence for procedure completion is ambiguous"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive ankle arthroscopy procedure summary.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. You also have tiered observations below as SUPPORTING CONTEXT ONLY.

--- SUPPORTING OBSERVATIONS (for reference) ---
{observation_context}
--- END OBSERVATIONS ---

**INSTRUCTIONS:**
1. Watch the video and generate a comprehensive summary
2. Use the observations above as supporting context to ensure completeness
3. Write a SINGLE cohesive narrative covering the ENTIRE {video_duration_formatted} procedure
4. Do not reference analysis segments or time windows - summarize the whole procedure as one

**Generate a comprehensive procedure summary with ALL of the following:**

1. **Procedure type** (e.g., anterior ankle arthroscopy, posterior ankle arthroscopy, combined)
2. **Ankle regions** examined/treated — confirm which regions were inspected:
   - Anterior tibiotalar joint (talar dome, tibial plafond)
   - Medial gutter, lateral gutter
   - Posterior compartment (if posterior approach)
   - Subtalar joint (if applicable)
3. **All significant findings** with locations, grades, and characteristics:
   - OCD/OLT: Berndt & Harty stage, talar dome zone, size
   - Cartilage: Outerbridge grade, surface (talar dome vs tibial plafond)
   - Impingement: Scranton & McDermott grade, type (bony vs soft tissue)
   - Ligaments: ATFL, CFL, deltoid, syndesmosis integrity
   - Posterior: os trigonum status, FHL condition
   - Loose bodies: present or absent
4. **Negative findings** - structures examined and found NORMAL (critical for documentation)
5. **All instruments and implants** used (note small joint 2.7mm scope, distraction device)
6. **Positioning and setup** - patient position, distraction method, tourniquet
7. **Perioperative data** - tourniquet time estimate, EBL estimate
8. **Standard of care confirmation:**
   - Diagnostic arthroscopy performed before intervention?
   - Relevant ankle regions inspected?
   - All identified pathology addressed?
9. **Portals used** - AM, AL, PL, PM, accessory
10. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- Code procedures that were performed and documented
- Use ankle arthroscopy CPT codes (29891-29899)
- Include laterality modifiers where applicable
- Each code should have justification citing specific observations

Write the procedure_summary as a flowing clinical narrative suitable for the medical record, NOT a concatenation of segment summaries.

Respond in JSON format matching the schema."""

# ============================================================================
# JSON Schema Instructions - Ankle-specific
# ============================================================================

ACTIVE_THINKING_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Two sentences describing current observation
  "primary_activity": string,         // What is happening (examination, intervention, etc.)
  "anatomical_location": string,      // Region: anterior_tibiotalar, medial_gutter, lateral_gutter, posterior_compartment, subtalar_joint
  "structures_visualized": [string],  // Structures seen (talar_dome, tibial_plafond, ATFL, deltoid, synovium, FHL, os_trigonum, etc.)
  "positioning_setup": string,        // Patient positioning if visible (supine, prone, distraction) or null
  "instruments_detected": [string],   // Only instruments clearly visible
  "portal_approach": string,          // AM, AL, PL, PM, or null if not determinable
  "safety_flags": [string]            // ONLY clinical concerns - NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Region: anterior_tibiotalar, medial_gutter, lateral_gutter, posterior_compartment, subtalar_joint
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns - NEVER video quality
  "brief_event": string,              // 3-5 word summary for timeline
  "portal_approach": string,          // AM, AL, PL, PM, or null
  "pathology_detail": {               // Include only if pathology observed
    "ocd_olt": {
      "berndt_harty_stage": string,   // I, II, III, IV
      "talar_zone": string,           // medial, central, lateral (posteromedial, anterolateral for common locations)
      "size_estimate": string,        // e.g., "10mm x 8mm"
      "notes": string
    },
    "cartilage": {
      "outerbridge_grade": string,    // 0, I, II, III, IV
      "surface": string,             // talar_dome_medial, talar_dome_lateral, tibial_plafond, etc.
      "size_description": string,
      "notes": string
    },
    "impingement": {
      "type": string,                 // anterior_bony, anterior_soft_tissue, posterior_bony, posterior_soft_tissue
      "scranton_mcdermott_grade": string,  // I, II, III, IV (for anterior)
      "notes": string
    },
    "ligaments": {
      "atfl": string,                 // intact, partial_tear, complete_tear
      "cfl": string,
      "deltoid": string,
      "syndesmosis": string,          // stable, unstable, widening_mm
      "notes": string
    },
    "posterior": {
      "os_trigonum": string,          // absent, present_fused, present_unfused, stieda_process
      "fhl": string,                  // normal, tenosynovitis, stenosis, partial_tear
      "notes": string
    },
    "synovium": string,               // normal, hypertrophic, inflamed, impingement_tissue
    "loose_bodies": string,           // "none" or description (size, location, number, cartilaginous/osseous)
    "other": string
  },
  "negative_findings": [string],      // Structures examined and found NORMAL
  "diagnostic_vs_intervention": string // "diagnostic", "intervention", or "transition"
}"""

SHORT_TERM_JSON_SCHEMA = """Given the deep thought analyses from the last ~5 minutes, produce ONLY valid JSON with:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "anatomical_location": string,           // Regions covered
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns - NEVER video quality
  "regions_examined": [string],            // Ankle regions examined so far (anterior_tibiotalar, medial_gutter, lateral_gutter, posterior_compartment, subtalar_joint)
  "cumulative_negative_findings": [string] // Running list of structures confirmed normal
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
    "structure": string,              // talar_dome, tibial_plafond, ATFL, CFL, deltoid, syndesmosis, os_trigonum, FHL, synovium, etc.
    "description": string,            // Detailed finding description
    "classification": string,         // Berndt & Harty stage, Outerbridge grade, Scranton & McDermott grade, tear type, etc.
    "location": string,               // Specific anatomical location (e.g., posteromedial talar dome, anterior tibial plafond)
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc.
    "technique": string,              // microfracture, debridement, osteophyte_removal, os_trigonum_excision, fhl_release, loose_body_removal, synovectomy, oats, arthrodesis_prep
    "details": string,                // Technique specifics (e.g., "6 microfracture holes at 3-4mm spacing")
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "negative_findings": [string],      // Structures examined and found normal
  "regions_examined": [string],       // Ankle regions inspected
  "standard_of_care": {
    "diagnostic_survey_performed": boolean,
    "diagnostic_survey_justification": string,
    "relevant_regions_inspected": boolean,
    "relevant_regions_inspected_justification": string,
    "all_pathology_addressed": boolean,
    "all_pathology_addressed_justification": string
  },
  "positioning": string,              // Patient positioning description (supine/prone, distraction method)
  "tourniquet_time_estimate": string,  // Estimated tourniquet time
  "portals_used": [string],           // AM, AL, PL, PM, accessory
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

# Note: Variable named MULTIPASS_LESION_PROMPT for compatibility with ltsm_analyze.py
# but content is ankle pathology verification (OCD, impingement, ligament injury, etc.)
MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during ankle arthroscopy video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real structural abnormality confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Osteochondral Defect (OCD/OLT):**
- Berndt & Harty staging:
  * Stage I: Subchondral compression — may appear as softened/discolored cartilage with intact surface
  * Stage II: Partially detached fragment — cartilage flap visible, partially attached
  * Stage III: Completely detached but non-displaced — fragment in situ but free
  * Stage IV: Displaced fragment — loose body in joint
- Confirm talar dome zone (posteromedial most common, then anterolateral)
- Estimate size of defect
- Must distinguish from normal cartilage surface variation or probe indentation

**Cartilage Damage:**
- Confirm Outerbridge grade (0-IV) on talar dome or tibial plafond:
  * I: Softening only (probe indentation without recovery)
  * II: Partial-thickness fissuring, fibrillation, or fragmentation <50% depth
  * III: Deep fissuring/fragmentation >50% depth, not to bone
  * IV: Exposed subchondral bone visible
- Note whether on talar dome (which zone) or tibial plafond

**Anterior Impingement:**
- Scranton & McDermott classification:
  * Grade I: Synovial impingement, <3mm spur
  * Grade II: Osteochondral reaction, >3mm spur
  * Grade III: Significant exostosis with or without fragmentation
  * Grade IV: Pantalar arthritis
- Distinguish bony impingement (osteophytes) from soft tissue impingement (synovial/capsular)

**Posterior Impingement:**
- Os trigonum: fused vs unfused, size
- Stieda process (elongated lateral tubercle of talus)
- FHL impingement/tenosynovitis
- Must distinguish from normal posterior anatomy

**Ligament Injury:**
- ATFL: partial vs complete tear, scarring, laxity
- CFL: integrity
- Deltoid complex: superficial vs deep component injury
- Syndesmosis: AITFL, PITFL, IOL — arthroscopic stress test (>2mm widening = unstable)
- Must distinguish from normal ligament with slight laxity or probe-induced motion

**Loose Bodies:**
- Confirm free-floating or trapped cartilaginous/osseous fragments
- Distinguish from normal synovial fronds, debris, or tissue strands
- May be related to OCD Stage IV

**NEGATIVE FINDINGS (CRITICAL):**
For structures examined and found normal, explicitly document:
- "Talar dome medial zone examined — cartilage intact, Outerbridge 0"
- "ATFL visualized — intact, no laxity"
- "Syndesmosis probed — stable, no widening"
- "No os trigonum identified posteriorly"
- "Tibial plafond cartilage — Outerbridge 0, normal"

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "talar_dome",
      "classification": "OCD_Berndt_Harty_III",
      "location": "posteromedial_talar_dome",
      "details": "Stage III OCD with completely detached but non-displaced osteochondral fragment on posteromedial talar dome, approximately 12mm x 8mm",
      "outerbridge_grade": "IV",
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Clear osteochondral fragment visible, detached from subchondral bone"
    }}
  ],
  "negative_findings": [
    "ATFL visualized — intact, no laxity",
    "Tibial plafond cartilage — Outerbridge 0, normal",
    "Syndesmosis — stable on arthroscopic stress testing"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Normal synovial fold in anterolateral gutter, not impingement tissue"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of an ankle arthroscopy video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING ANKLE ARTHROSCOPY INTERVENTIONS**

Ankle arthroscopic interventions include:

**Debridement (soft tissue):**
Shaver removes hypertrophic synovium, scar tissue, or impingement tissue. You see the shaver engaging soft tissue in the gutter or anterior recess.

**Osteophyte Removal / Anterior Impingement Excision:**
Burr or osteotome removes bony spurs from the anterior tibial lip or talar neck. You see the instrument engaging bone, removing bony fragments. Afterward, a smooth contour remains.

**OCD/OLT Debridement:**
Curette or shaver removes unstable cartilage and loose fragments from the talar dome. You see the instrument debriding damaged cartilage down to a stable rim.

**Microfracture:**
Microfracture awl/pick creating holes in exposed subchondral bone at the OCD site. You see the awl being positioned and driven into bone, creating bleeding points. Typically 3-4mm spacing between holes.

**OATS (Osteochondral Autograft Transfer System):**
Cylindrical plug of bone and cartilage harvested and transplanted. Complex multi-step procedure.

**Os Trigonum Excision:**
Posterior approach — burr or osteotome detaches os trigonum from posterior talus. You see the instrument engaging the os trigonum, separating it from the talus, and removing the fragment.

**FHL Release / Decompression:**
Release of the FHL tendon sheath in the posterior compartment. You see the instrument releasing fibrous bands or tenosynovium around the FHL tendon.

**Loose Body Removal:**
Grasper retrieves free-floating cartilaginous or osseous fragments from the joint.

**Synovectomy:**
Shaver removes inflamed synovial tissue, typically in gutters or anterior recess.

**Arthrodesis Surface Preparation:**
Burr removes articular cartilage from tibial plafond and talar dome to prepare for fusion. You see systematic cartilage removal down to bleeding subchondral bone.

**Ligament Assessment/Repair:**
Probing to assess ATFL, deltoid, syndesmosis stability. Repair if applicable (suture anchors).

**CRITICAL DISTINCTION:**
- Diagnostic probing (touching/testing a structure with a probe) is NOT an intervention
- Instrument insertion/positioning is NOT an intervention
- Only document interventions where therapeutic action ACTUALLY COMPLETES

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
      "finding_id": "F1 or null",
      "technique": "microfracture",
      "details": "Microfracture of posteromedial talar dome OCD, approximately 6 holes at 3-4mm spacing using microfracture awl",
      "instruments_used": ["microfracture_awl", "curette"],
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS",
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
}}"""

MULTIPASS_QUALITY_PROMPT = """You are analyzing an ankle arthroscopy video to assess procedure completeness and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess diagnostic survey completeness, standard of care compliance, positioning, and perioperative data.

**1. Region Completeness (Standard of Care):**
A thorough diagnostic ankle arthroscopy should systematically examine:
- Anterior tibiotalar joint (talar dome, tibial plafond, anterior capsule/synovium)
- Medial gutter (medial malleolus, deltoid ligament, medial talar dome)
- Lateral gutter (lateral malleolus, lateral ligaments ATFL/CFL, lateral talar dome)
- Central talar dome (medial, central, lateral zones — systematic probing)
- Posterior compartment (if posterior approach used): os trigonum area, FHL tendon, posterior capsule
- Subtalar joint (if indicated): posterior facet

For each region, indicate: inspected (true/false) and confidence level.

**2. Standard of Care Verification:**
- Was a diagnostic arthroscopy performed BEFORE any intervention?
- Were relevant ankle regions systematically inspected?
- Was all identified pathology addressed or documented as deferred?
- Were neurovascular structures protected (appropriate portal placement)?

**3. Positioning and Setup:**
- Patient position (supine for anterior approach, prone/lateral for posterior)
- Distraction method (noninvasive strap, invasive distractor, or none)
- Tourniquet presence and location (thigh vs calf)

**4. Perioperative Data:**
- Tourniquet time estimation from procedure timestamps
- EBL estimation from fluid clarity assessment:
  * Clear fluid throughout = minimal EBL
  * Mildly pink-tinged = small EBL
  * Significantly blood-tinged = moderate EBL

**5. Visualization Quality:**
- Fluid clarity assessment (small joint = more challenging)
- Camera/scope quality (2.7mm scope has smaller field of view)
- Visualization adequate for documentation?

**CRITICAL:** Only report what you actually observe. Do not assume regions were inspected if not visible in the video.

Respond with JSON:
{{
  "diagnostic_survey": {{
    "regions_inspected": [
      {{"region": "anterior_tibiotalar", "confidence": "high"}},
      {{"region": "medial_gutter", "confidence": "medium"}},
      {{"region": "lateral_gutter", "confidence": "high"}},
      {{"region": "central_talar_dome", "confidence": "high"}},
      {{"region": "posterior_compartment", "confidence": "low"}},
      {{"region": "subtalar_joint", "confidence": "low"}}
    ],
    "survey_appears_complete": true,
    "survey_completeness_justification": "string"
  }},
  "standard_of_care": {{
    "diagnostic_survey_before_intervention": true,
    "diagnostic_survey_before_intervention_justification": "string",
    "relevant_regions_inspected": true,
    "relevant_regions_inspected_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "distraction_method": "noninvasive strap",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "45 minutes",
    "ebl_estimate": "minimal - fluid clear throughout",
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS"
  }},
  "visualization_quality": {{
    "fluid_clarity": "good",
    "camera_quality": "adequate - 2.7mm small joint scope",
    "documentation_adequate": true
  }},
  "portals_used": ["AM", "AL"]
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt - Focused verification of findings & interventions
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for ankle arthroscopy procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- OCD/OLT: Confirm Berndt & Harty stage — is the fragment detached? Displaced? Estimate size.
- Cartilage: Confirm Outerbridge grade by visual depth. Is bone exposed (IV) or just fibrillation (II)?
- Impingement: Confirm Scranton & McDermott grade. Is there actual bony spur or just soft tissue?
- Ligaments: ATFL, CFL, deltoid, syndesmosis — confirm integrity. Distinguish partial from complete tear.
- Posterior: Is there actually an os trigonum? FHL tenosynovitis?
- Loose bodies: Are they real cartilaginous/osseous fragments or just debris?

**Intervention verification:**
- Did the intervention actually complete? (debridement vs just probing)
- Was the correct technique used? (microfracture awl vs probe, burr vs shaver)
- Was the intervention on the correct structure/location?
- For microfracture: were holes actually created with bleeding bone visible?
- For osteophyte removal: was bone actually resected?

**Negative findings verification:**
- For structures claimed as normal, do they indeed appear normal?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a finding is real but details are slightly off (e.g., Berndt & Harty II vs III), INCLUDE it with corrected details
- Only REJECT if the finding genuinely does not exist

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE (Ankle Arthroscopy CPT):**
- 29891: Ankle arthroscopy, surgical
- 29892: Ankle arthroscopy, arthrodesis
- 29893: Plantar fasciotomy
- 29894: Removal of loose body, ankle
- 29895: Synovectomy, ankle
- 29897: Debridement, limited, ankle
- 29898: Debridement, extensive, ankle
- 29899: Ankle arthroscopy with microfracture/OCD treatment
- ICD-10: M24.17 (loose body ankle), M93.27 (OCD talus), M77.3 (calcaneal spur), M25.57 (ankle pain), M19.07 (ankle OA), M87.07 (AVN talus)

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "talar_dome",
      "classification": "OCD_Berndt_Harty_III",
      "location": "posteromedial_talar_dome",
      "outerbridge_grade": "IV",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "microfracture",
      "details": "Microfracture of posteromedial talar dome OCD with awl, 6 holes at 3-4mm spacing",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "ATFL intact — no laxity on probing",
    "Tibial plafond cartilage — Outerbridge 0, normal",
    "Syndesmosis stable on arthroscopic stress testing"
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
    "cpt_codes": [{{"code": "29899", "description": "Ankle arthroscopy with microfracture/OCD treatment", "justification": "Verified microfracture of posteromedial talar dome OCD"}}],
    "icd10_codes": [{{"code": "M93.27", "description": "Osteochondritis dissecans of talus", "justification": "Stage III OCD confirmed on posteromedial talar dome"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt - Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for an ankle arthroscopy.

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
- Include: positioning/setup, distraction method, portals used, diagnostic arthroscopy findings, negative findings, interventions performed, outcome
- Be specific about techniques (e.g., "microfracture of posteromedial talar dome OCD with 6 holes at 3-4mm spacing" not just "OCD treatment")
- Explicitly state negative findings (e.g., "ATFL was intact without laxity, tibial plafond cartilage was Outerbridge 0")
- Include standard of care confirmation (diagnostic survey performed, relevant regions examined)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough - this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Relevant ankle regions were systematically inspected
2. Diagnostic arthroscopy was completed before intervention
3. All identified pathology was addressed (or note why not)

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.
This is a documentation requirement - absence of mention is NOT the same as normal.

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Left ankle arthroscopy was performed with the patient supine with a noninvasive distraction strap and tourniquet on the upper thigh. Anteromedial and anterolateral portals were established with care to protect the superficial peroneal nerve and saphenous vein. Diagnostic arthroscopy revealed a complete examination of the anterior tibiotalar joint, medial and lateral gutters, and central talar dome. The ATFL was intact without laxity. The deltoid ligament and syndesmosis were stable. A Berndt & Harty Stage III osteochondral defect measuring approximately 12mm x 8mm was identified on the posteromedial talar dome with Outerbridge Grade IV changes and exposed subchondral bone. The tibial plafond cartilage was intact (Outerbridge 0). The defect was debrided to a stable rim using a curette, and microfracture was performed with 6 holes at 3-4mm spacing using a microfracture awl with good bleeding from each hole. No loose bodies were identified. No anterior or posterior impingement was noted. Tourniquet time was approximately 50 minutes with minimal estimated blood loss."

**BAD EXAMPLE:**
"Ankle arthroscopy. OCD found on talus. Microfracture performed. Ligaments looked okay."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from an ankle arthroscopy into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, structures visible, positioning
- Deep (60s windows): Detailed pathology classification, negative findings, diagnostic vs intervention
- Short (5min windows): Aggregated trends, region tracking, cumulative negative findings
- Long (15min windows): Comprehensive summaries with findings, interventions, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Explicitly list ALL negative findings (structures examined and found normal)
- Include diagnostic survey tracking (regions inspected)
- Include standard of care, positioning, perioperative data
- Include billing codes from Long tier data
- Document any contradictions you resolved and how
- Include portals used and distraction method

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "talar_dome",
      "description": "Stage III OCD on posteromedial talar dome, approximately 12mm x 8mm",
      "classification": "OCD_Berndt_Harty_III",
      "location": "posteromedial_talar_dome",
      "outerbridge_grade": "IV",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "microfracture",
      "details": "Microfracture of posteromedial talar dome OCD, 6 holes at 3-4mm spacing",
      "instruments_used": ["curette", "microfracture_awl"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "ATFL intact — no laxity on probing",
    "Tibial plafond cartilage — Outerbridge 0, normal",
    "Syndesmosis stable on arthroscopic stress testing"
  ],
  "regions_examined": [
    "anterior_tibiotalar",
    "medial_gutter",
    "lateral_gutter",
    "central_talar_dome"
  ],
  "standard_of_care": {{
    "diagnostic_survey_performed": true,
    "diagnostic_survey_justification": "string",
    "relevant_regions_inspected": true,
    "relevant_regions_inspected_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "distraction_method": "noninvasive strap",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "50 minutes",
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "portals_used": ["AM", "AL"],
  "instruments_detected": ["2.7mm_arthroscope", "probe", "curette", "microfracture_awl", "shaver"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "29899", "description": "Ankle arthroscopy with microfracture/OCD treatment", "justification": "string"}}],
    "icd10_codes": [{{"code": "M93.27", "description": "Osteochondritis dissecans of talus", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported Berndt & Harty II, Long_1 reported Stage III", "resolution": "Classified as Stage III per Long tier (more context, fragment clearly detached)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated ankle arthroscopy report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. Either VERIFY (the finding exists) or REJECT (not seen / misidentified)
4. If verified but details need correction (e.g., Berndt & Harty II not III), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. Verify or reject - remember: instrument visibility is NOT intervention completion

**NEGATIVE FINDINGS VERIFICATION:**
- For each claimed negative finding, confirm the structure was actually examined
- Remove any that weren't actually visualized in the video

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**PATHOLOGY VERIFICATION CRITERIA:**
- OCD/OLT: Confirm Berndt & Harty stage — is fragment detached? Displaced? Confirm zone and size.
- Cartilage: Confirm Outerbridge grade by visual depth (bone exposed = IV, fibrillation = II)
- Impingement: Confirm Scranton & McDermott grade (bony spur measurement, soft tissue mass)
- Ligaments: ATFL, CFL, deltoid, syndesmosis — confirm integrity vs tear type
- Posterior: Os trigonum presence/absence, FHL condition
- Loose bodies: Distinguish from normal synovial fronds or debris

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "talar_dome",
      "description": "Stage III OCD confirmed on posteromedial talar dome",
      "classification": "OCD_Berndt_Harty_III",
      "location": "posteromedial_talar_dome",
      "outerbridge_grade": "IV",
      "timestamp": "MM:SS",
      "verification_note": "Clear osteochondral fragment visible, detached but non-displaced, with exposed subchondral bone"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "microfracture",
      "details": "Microfracture confirmed with awl creating holes in subchondral bone, bleeding visible",
      "instruments_used": ["microfracture_awl", "curette"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Awl engaging subchondral bone observed, bleeding from holes confirmed"
    }}
  ],
  "verified_negative_findings": [
    "ATFL intact — confirmed no laxity at 05:30",
    "Tibial plafond cartilage — Outerbridge 0, normal surface confirmed at 03:15"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "synovium",
      "description": "Hypertrophic synovitis in lateral gutter",
      "classification": "synovitis",
      "location": "lateral_gutter",
      "outerbridge_grade": null,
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
  "diagnostic_survey": {{
    "regions_inspected": [
      {{"region": "anterior_tibiotalar", "confidence": "high"}},
      {{"region": "medial_gutter", "confidence": "high"}},
      {{"region": "lateral_gutter", "confidence": "high"}},
      {{"region": "central_talar_dome", "confidence": "high"}},
      {{"region": "posterior_compartment", "confidence": "low"}},
      {{"region": "subtalar_joint", "confidence": "low"}}
    ],
    "survey_appears_complete": true,
    "survey_completeness_justification": "string"
  }},
  "standard_of_care": {{
    "diagnostic_survey_before_intervention": true,
    "diagnostic_survey_before_intervention_justification": "string",
    "relevant_regions_inspected": true,
    "relevant_regions_inspected_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "distraction_method": "noninvasive strap",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "50 minutes",
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "portals_used": ["AM", "AL"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "29899", "description": "Ankle arthroscopy with microfracture/OCD treatment", "justification": "Verified microfracture of posteromedial talar dome OCD"}}],
    "icd10_codes": [{{"code": "M93.27", "description": "Osteochondritis dissecans of talus", "justification": "Stage III OCD confirmed on posteromedial talar dome"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for an ankle arthroscopy based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, distraction method, portals used, diagnostic arthroscopy findings, negative findings, interventions performed, outcome
- Be specific about techniques (e.g., "microfracture of posteromedial talar dome OCD with 6 holes at 3-4mm spacing" not just "OCD treatment")
- Be specific about classifications (e.g., "Berndt & Harty Stage III" not just "osteochondral defect")
- Explicitly state negative findings (e.g., "ATFL was intact without laxity, tibial plafond cartilage was Outerbridge 0")
- Include standard of care confirmation (diagnostic survey performed, relevant regions examined)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Relevant ankle regions were systematically inspected
2. Diagnostic arthroscopy was completed before intervention
3. All identified pathology was addressed (or note why not)

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.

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
            "description": "Type of procedure (e.g., anterior ankle arthroscopy, posterior ankle arthroscopy, combined anterior/posterior)",
        },
        "joint_and_region": {
            "type": "STRING",
            "description": "Joint and region examined (e.g., right ankle tibiotalar joint, left ankle posterior compartment)",
        },
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                    },
                    "anatomical_region": {
                        "type": "STRING",
                        "description": "Ankle region being examined/treated (anterior_tibiotalar, medial_gutter, lateral_gutter, posterior_compartment, subtalar_joint)",
                    },
                },
                "required": ["phase_name", "start_time", "end_time"],
            },
        },
        "findings": {
            "type": "ARRAY",
            "description": "All pathology findings with detailed classification",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {
                        "type": "STRING",
                        "description": "Finding ID (F1, F2, etc.)",
                    },
                    "structure": {
                        "type": "STRING",
                        "description": "Anatomical structure affected (talar_dome, tibial_plafond, ATFL, CFL, deltoid, syndesmosis, os_trigonum, FHL, synovium, etc.)",
                    },
                    "description": {
                        "type": "STRING",
                        "description": "Detailed finding description",
                    },
                    "location": {
                        "type": "STRING",
                        "description": "Specific anatomical location (e.g., posteromedial talar dome, anterior tibial lip, lateral gutter)",
                    },
                    "classification": {
                        "type": "OBJECT",
                        "description": "Pathology classification details",
                        "properties": {
                            "type": {
                                "type": "STRING",
                                "description": "e.g., OCD_Berndt_Harty_III, anterior_impingement_Scranton_II, partial_tear, complete_tear, synovitis",
                            },
                            "grade": {
                                "type": "STRING",
                                "description": "Severity grade (e.g., Outerbridge I-IV, Berndt & Harty I-IV, Scranton & McDermott I-IV)",
                            },
                            "chronicity": {
                                "type": "STRING",
                                "description": "acute, subacute, chronic",
                            },
                        },
                    },
                    "size": {
                        "type": "STRING",
                        "description": "Size description (e.g., 12mm x 8mm)",
                    },
                    "talar_dome_zone": {
                        "type": "STRING",
                        "description": "Zone on talar dome if applicable (medial, central, lateral, posteromedial, anterolateral)",
                    },
                    "anatomical_region": {
                        "type": "STRING",
                        "description": "Ankle region (anterior_tibiotalar, medial_gutter, lateral_gutter, posterior_compartment, subtalar_joint)",
                    },
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },
        "negative_findings": {
            "type": "ARRAY",
            "description": "Structures examined and found normal — REQUIRED for complete documentation",
            "items": {"type": "STRING"},
        },
        "techniques_performed": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {
                        "type": "STRING",
                        "description": "Intervention ID (I1, I2, etc.)",
                    },
                    "name": {"type": "STRING"},
                    "finding_id": {
                        "type": "STRING",
                        "description": "Links to finding (F1, F2, etc.)",
                    },
                    "location": {"type": "STRING"},
                    "details": {"type": "STRING"},
                    "instruments_used": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                    },
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["name"],
            },
        },
        "instruments_used": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "implants_devices": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "name": {"type": "STRING"},
                    "manufacturer": {"type": "STRING"},
                    "quantity": {"type": "INTEGER"},
                },
                "required": ["name"],
            },
        },
        "standard_of_care_confirmation": {
            "type": "OBJECT",
            "description": "Verification that standard of care was met",
            "properties": {
                "diagnostic_survey_performed": {"type": "BOOLEAN"},
                "diagnostic_survey_justification": {"type": "STRING"},
                "relevant_regions_inspected": {"type": "BOOLEAN"},
                "relevant_regions_inspected_justification": {"type": "STRING"},
                "all_pathology_addressed": {"type": "BOOLEAN"},
                "all_pathology_addressed_justification": {"type": "STRING"},
            },
        },
        "diagnostic_survey": {
            "type": "OBJECT",
            "description": "Which ankle regions were inspected during diagnostic survey",
            "properties": {
                "regions_inspected": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"},
                },
                "survey_complete": {"type": "BOOLEAN"},
            },
        },
        "portals_used": {
            "type": "ARRAY",
            "description": "Arthroscopic portals established (AM, AL, PL, PM, accessory)",
            "items": {"type": "STRING"},
        },
        "positioning": {
            "type": "OBJECT",
            "description": "Patient positioning and setup",
            "properties": {
                "patient_position": {"type": "STRING"},
                "distraction_method": {"type": "STRING"},
                "tourniquet": {"type": "STRING"},
            },
        },
        "perioperative": {
            "type": "OBJECT",
            "description": "Perioperative data estimates",
            "properties": {
                "tourniquet_time": {"type": "STRING"},
                "ebl_estimate": {"type": "STRING"},
            },
        },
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
                "modifiers": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"},
                },
            },
            "required": ["cpt_codes", "icd10_codes"],
        },
        "procedure_summary": {
            "type": "STRING",
            "description": "Comprehensive narrative of the procedure including negative findings and standard of care confirmation",
        },
        "operative_attestation": {
            "type": "STRING",
            "description": "Placeholder for surgeon-customizable attestation language",
        },
        "complications": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "estimated_blood_loss": {"type": "STRING"},
        "tourniquet_time": {"type": "STRING"},
    },
    "required": [
        "procedure_type",
        "joint_and_region",
        "findings",
        "negative_findings",
        "standard_of_care_confirmation",
        "billing_codes",
        "procedure_summary",
    ],
}
