"""
Cartilage Restoration Procedure Configuration

Supports: microfracture, OATS/mosaicplasty, OCA (osteochondral allograft), ACI/MACI,
BioCartilage/scaffold-augmented microfracture, DeNovo NT, chondroplasty, drilling
(retrograde/antegrade for subchondral cysts).

Joints: knee (MFC, LFC, trochlea, patella), ankle (talar dome), shoulder (glenoid, humeral head).

Enhanced with:
- Outerbridge (I-IV) and ICRS (0-4) classification systems
- Lesion characterization: location, size (L x W mm), depth, containment, subchondral bone quality
- Graft sizing, placement verification, and fixation assessment
- Multi-pass synthesis and reconciliation pipeline
- 3-phase post-tier synthesis (Consolidation → Verification → Narrative)
"""

PROCEDURE_NAME = "Cartilage Restoration"

PROCEDURE_CONTEXT = "[PROCEDURE: Cartilage restoration surgery — includes microfracture, OATS/mosaicplasty, OCA, ACI/MACI, BioCartilage, DeNovo NT, chondroplasty, and subchondral drilling]"

# ============================================================================
# Tier Prompts — 4-tier LTSM pipeline
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live cartilage restoration procedure.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Anatomical structures visible — joint surface, articular cartilage, subchondral bone, surrounding soft tissue
2. Current anatomical location — knee compartment (MFC, LFC, trochlea, patella), ankle (talar dome), shoulder (glenoid, humeral head)
3. Instruments visible — curettes, awls/picks, core harvesters, sizing guides, tamps, periosteal elevator, graft delivery systems, shaver
4. Lesion characteristics if visible — size, depth, containment status, subchondral bone quality
5. Procedure phase — lesion preparation, graft harvest, graft sizing, graft implantation, fixation, adjunct treatment

Note: Fluid turbidity, bone marrow fat globules (post-microfracture), light reflections, and scope repositioning are normal — not safety concerns.
Note: Bleeding from microfracture holes is expected and desired — not a safety flag.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing cartilage restoration video.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Lesion Characterization:**
- Joint and surface: knee (MFC, LFC, trochlea, patella), ankle (talar dome), shoulder (glenoid, humeral head)
- Lesion location, size estimate (length x width mm), depth
- Containment: contained (surrounded by healthy cartilage rim) vs uncontained (extends to edge/shoulder lesion)
- Subchondral bone quality: intact, sclerotic, cystic, edematous

**Cartilage Damage Grading (if applicable):**
- Outerbridge classification:
  * Grade I: Softening/swelling of cartilage
  * Grade II: Partial-thickness fissuring/fragmentation (<50% depth)
  * Grade III: Fissuring/fragmentation (>50% depth, not to bone)
  * Grade IV: Exposed subchondral bone
- ICRS grading:
  * Grade 0: Normal
  * Grade 1: Nearly normal (superficial lesions, soft indentation)
  * Grade 2: Abnormal (lesions extending <50% cartilage depth)
  * Grade 3: Severely abnormal (>50% depth, down to but not through subchondral bone)
  * Grade 4: Severely abnormal (through subchondral bone)

**Procedure-Specific Observations:**
- Microfracture: awl/pick technique, hole spacing (3-4mm apart), marrow ooze/fat droplets, clot formation
- OATS/Mosaicplasty: donor site harvest (lateral trochlear ridge, femoral condyle periphery), core diameter, recipient site preparation, graft seating (flush/proud/recessed), number of plugs
- OCA (allograft): graft sizing, press-fit or fixation method, graft-host junction congruency, graft stability
- ACI/MACI: lesion debridement, periosteal flap or membrane placement, fibrin glue seal, watertight closure assessment
- BioCartilage/scaffold: lesion preparation, scaffold placement, fibrin glue application
- DeNovo NT: lesion preparation, particulated cartilage application, fibrin glue seal
- Chondroplasty: debridement extent, stable rim creation, smoothing technique
- Drilling: retrograde vs antegrade, targeting of subchondral cysts, drill diameter

**Negative Findings (CRITICAL):**
- Explicitly document structures examined and found NORMAL
- Example: "Surrounding cartilage rim intact with good containment"
- Example: "Subchondral bone appears healthy, no sclerosis or cyst formation"

**Diagnostic vs Intervention:**
- Clearly distinguish diagnostic visualization from therapeutic intervention
- Note transition from lesion assessment to treatment phase

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- safety_flags = clinical concerns ONLY (subchondral fracture, thermal injury, graft subsidence, graft dislodgement, incomplete containment, excessive bleeding beyond expected) — NEVER video artifacts
- Fluid turbidity, bone marrow fat globules, bleeding from microfracture holes, scope cleaning, repositioning are normal — not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a cartilage restoration procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Joint surfaces examined so far
- Lesion characterization: location, size, depth, containment, Outerbridge/ICRS grade
- Subchondral bone quality assessment
- Procedure technique being employed (microfracture, OATS, OCA, ACI/MACI, BioCartilage, DeNovo NT, chondroplasty, drilling)
- Interventions that were clearly performed and completed
- Running list of negative findings (structures examined and found normal)

**Lesion Tracking:**
Track all cartilage lesions identified:
- Lesion location and surface
- Size estimate (length x width mm)
- Outerbridge grade / ICRS grade
- Containment status
- Treatment applied or planned

**Graft/Implant Tracking (if applicable):**
- Donor site(s) used
- Graft dimensions (core diameter, number of plugs)
- Graft seating assessment (flush, proud, recessed)
- Fixation method used
- Scaffold or membrane type

**Cumulative Negative Findings:**
Maintain a running list across segments of structures confirmed normal.

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a cartilage restoration procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Findings** — assign IDs (F1, F2), include Outerbridge/ICRS grade, lesion size, containment, subchondral bone quality, timestamps
2. **Interventions** — assign IDs (I1, I2), link to finding IDs, include technique details (microfracture hole count/spacing, graft diameter, plug count, scaffold type)
3. **Negative Findings** — explicitly list all structures examined and found normal
4. **Graft/Implant Assessment** — seating (flush/proud/recessed), stability, graft-host congruency, fixation adequacy

**Lesion Classification Documentation:**
- Outerbridge grade (I-IV) with supporting description
- ICRS grade (0-4) if applicable
- Lesion dimensions (length x width mm, depth estimate)
- Containment: contained vs uncontained
- Subchondral bone: intact, sclerotic, cystic, edematous

**Procedure-Specific Documentation:**
- Microfracture: number of holes, spacing, marrow ooze quality, clot formation assessment
- OATS/Mosaicplasty: donor site, core diameter(s), number of plugs, recipient site prep, graft seating, surface congruency
- OCA: graft sizing match, fixation method, graft-host junction, stability testing
- ACI/MACI: debridement quality, membrane/periosteal coverage, seal integrity, watertight closure
- BioCartilage/scaffold: preparation adequacy, scaffold positioning, fibrin glue coverage
- DeNovo NT: lesion preparation, tissue coverage, fibrin glue seal quality
- Chondroplasty: extent of debridement, stable rim achieved, smoothing quality
- Drilling: approach (retrograde/antegrade), cyst targeting accuracy, drill diameter

**Positioning & Setup:**
- Patient position (supine, lateral decubitus, prone)
- Extremity positioning (leg holder, foot of table, traction)
- Tourniquet status if visible

**Perioperative Estimates:**
- Tourniquet time estimation from procedure timestamps
- EBL estimation from visual assessment of fluid clarity

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (subchondral fracture, thermal injury, graft subsidence/proud placement, graft dislodgement, incomplete containment) — NEVER video quality
- Generate billing codes only for completed procedures with timestamps
- Include negative findings — what was examined and found normal is as important as pathology

Billing code requirements:
- Generate ICD-10 and CPT codes only for procedures with sufficient documentary support
- CPT codes for cartilage restoration: 27415 (OCA knee), 27416 (osteochondral autograft knee), 29866 (OATS arthroscopic), 29867 (OCA arthroscopic), 27412 (ACI), 29879 (microfracture knee), 29877 (chondroplasty), 29897/29898 (debridement)
- ICD-10: M17.x (knee OA), M93.2x (OCD), M94.2x (chondromalacia)
- Each code's justification should cite specific observations
- Prefer conservative coding when evidence for procedure completion is ambiguous"""

FINAL_SYNTHESIS_PROMPT = """You are synthesizing a comprehensive cartilage restoration procedure summary.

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

1. **Procedure type** (microfracture, OATS/mosaicplasty, OCA, ACI/MACI, BioCartilage, DeNovo NT, chondroplasty, drilling)
2. **Joint and surface** treated — confirm all areas inspected
3. **Lesion characterization:**
   - Location, size (L x W mm), depth
   - Outerbridge grade (I-IV) and/or ICRS grade (0-4)
   - Containment: contained vs uncontained
   - Subchondral bone quality: intact, sclerotic, cystic, edematous
4. **Negative findings** — structures examined and found NORMAL (critical for documentation)
5. **Procedure details:**
   - Microfracture: hole count, spacing, marrow ooze quality
   - OATS: donor site, core diameter, plug count, graft seating
   - OCA: graft sizing, fixation, congruency
   - ACI/MACI: membrane coverage, seal integrity
   - BioCartilage/scaffold: positioning, fibrin coverage
   - DeNovo NT: tissue coverage, seal quality
   - Chondroplasty: extent, stable rim
   - Drilling: approach, cyst targeting, drill diameter
6. **All instruments and implants** used
7. **Positioning and setup** — patient position, extremity positioning, tourniquet
8. **Perioperative data** — tourniquet time estimate, EBL estimate
9. **Standard of care confirmation:**
   - Diagnostic arthroscopy performed before intervention?
   - All compartments inspected?
   - All identified pathology addressed?
   - Graft seating verified (flush, not proud/subsided)?
10. **Accurate CPT and ICD-10 billing codes** based on documented procedures

**Billing codes:**
- CPT: 27415 (OCA knee), 27416 (osteochondral autograft knee), 29866 (OATS arthroscopic), 29867 (OCA arthroscopic), 27412 (ACI), 29879 (microfracture knee), 29877 (chondroplasty), 29897/29898 (debridement)
- ICD-10: M17.x (knee OA), M93.2x (OCD), M94.2x (chondromalacia)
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
  "primary_activity": string,         // What is happening (lesion assessment, preparation, graft harvest, implantation, etc.)
  "anatomical_location": string,      // Joint surface: MFC, LFC, trochlea, patella, talar dome, glenoid, humeral head
  "structures_visualized": [string],  // Structures seen (articular cartilage, subchondral bone, lesion rim, graft, scaffold, etc.)
  "lesion_visible": {                 // Include only if lesion is visible
    "location": string,               // e.g., "medial femoral condyle"
    "estimated_size": string,         // e.g., "15mm x 12mm"
    "containment": string             // "contained", "uncontained", "unclear"
  },
  "positioning_setup": string,        // Patient positioning if visible or null
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string]            // ONLY clinical concerns — NEVER video quality
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,         // Detailed observation of this 60-second segment
  "primary_activity": string,         // Key activities observed
  "anatomical_location": string,      // Joint surface: MFC, LFC, trochlea, patella, talar dome, glenoid, humeral head
  "instruments_detected": [string],   // Only instruments clearly visible
  "safety_flags": [string],           // ONLY clinical concerns — NEVER video quality
  "brief_event": string,              // 3-5 word summary for timeline
  "lesion_detail": {                  // Include only if lesion observed
    "location": string,               // Specific surface (e.g., "weight-bearing MFC")
    "size_estimate": string,          // e.g., "20mm x 15mm"
    "outerbridge_grade": string,      // 0, I, II, III, IV
    "icrs_grade": string,             // 0, 1, 2, 3, 4
    "depth": string,                  // "partial thickness", "full thickness", "to subchondral bone"
    "containment": string,            // "contained", "uncontained", "shoulder_lesion"
    "subchondral_bone": string,       // "intact", "sclerotic", "cystic", "edematous"
    "notes": string
  },
  "procedure_detail": {               // Include only if intervention observed
    "technique": string,              // "microfracture", "oats", "oca", "aci", "maci", "biocartilage", "denovo_nt", "chondroplasty", "drilling"
    "specifics": string,              // e.g., "6 microfracture holes at 3-4mm spacing", "8mm core harvested from lateral trochlear ridge"
    "graft_assessment": string,       // "flush", "slightly proud", "recessed", "good congruency", or null
    "notes": string
  },
  "negative_findings": [string],      // Structures examined and found NORMAL
  "normal_artifacts": [string],       // Expected findings: "marrow fat globules", "microfracture bleeding", "fluid turbidity"
  "diagnostic_vs_intervention": string // "diagnostic", "intervention", or "transition"
}"""

SHORT_TERM_JSON_SCHEMA = """Given the deep thought analyses from the last ~5 minutes, produce ONLY valid JSON with:
{
  "segment_analysis": string,              // Combined summary; <= 200 words; captures trends
  "primary_activity": string,              // Couple sentences summarizing key activities
  "anatomical_location": string,           // Regions covered
  "instruments_detected": [string],        // Unique instruments across all segments
  "safety_flags": [string],                // ONLY clinical concerns — NEVER video quality
  "lesions_tracked": [{                    // All lesions identified so far
    "location": string,
    "size": string,
    "outerbridge_grade": string,
    "icrs_grade": string,
    "containment": string,
    "subchondral_bone": string,
    "treatment_applied": string            // or "pending" / "none"
  }],
  "graft_implant_tracking": {              // If applicable
    "technique": string,
    "donor_site": string,
    "graft_dimensions": string,
    "number_of_plugs": string,
    "seating_assessment": string,
    "fixation_method": string,
    "scaffold_membrane_type": string
  },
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
    "structure": string,              // articular_cartilage, subchondral_bone, etc.
    "description": string,            // Detailed finding description
    "location": string,               // Specific surface (e.g., "weight-bearing MFC")
    "outerbridge_grade": string,      // I, II, III, IV or null
    "icrs_grade": string,             // 0, 1, 2, 3, 4 or null
    "size": string,                   // "20mm x 15mm" or null
    "containment": string,            // "contained", "uncontained", or null
    "subchondral_bone": string,       // "intact", "sclerotic", "cystic", "edematous", or null
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                     // I1, I2, etc.
    "finding_id": string,             // F1, F2, etc.
    "technique": string,              // microfracture, oats, oca, aci, maci, biocartilage, denovo_nt, chondroplasty, drilling
    "details": string,                // Technique specifics
    "graft_assessment": {             // Include for graft-based procedures
      "seating": string,              // "flush", "proud", "recessed"
      "congruency": string,           // "good", "acceptable", "poor"
      "stability": string,            // "stable", "questionable", "unstable"
      "fixation": string              // Method used
    },
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "negative_findings": [string],      // Structures examined and found normal
  "normal_artifacts_noted": [string],  // e.g., "marrow fat globules post-microfracture", "expected bleeding from holes"
  "standard_of_care": {
    "diagnostic_arthroscopy_first": boolean,
    "diagnostic_arthroscopy_first_justification": string,
    "all_compartments_inspected": boolean,
    "all_compartments_inspected_justification": string,
    "all_pathology_addressed": boolean,
    "all_pathology_addressed_justification": string,
    "graft_seating_verified": boolean,
    "graft_seating_verified_justification": string
  },
  "positioning": string,              // Patient positioning description
  "tourniquet_time_estimate": string,  // Estimated tourniquet time
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying cartilage lesion findings detected during cartilage restoration video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real cartilage lesion/defect confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**LESION VERIFICATION CRITERIA:**

**Cartilage Defect:**
- Confirm Outerbridge grade (I-IV) based on visible depth:
  * I: Softening only (probe indentation without recovery)
  * II: Partial-thickness fissuring, fibrillation, or fragmentation <50% depth
  * III: Deep fissuring/fragmentation >50% depth, not to subchondral bone
  * IV: Exposed subchondral bone visible
- Confirm ICRS grade (0-4) if distinguishable
- Estimate lesion dimensions (length x width mm)
- Assess containment: is the lesion surrounded by healthy cartilage rim (contained) or does it extend to an edge (uncontained)?
- Assess subchondral bone: intact, sclerotic (white/dense), cystic (cavitation), edematous

**Osteochondral Defect (OCD):**
- Confirm presence of cartilage AND bone involvement
- Assess fragment stability (attached, partially detached, loose body)
- Note if subchondral bone is intact or disrupted

**Subchondral Pathology:**
- Confirm cysts, sclerosis, or bone edema signs
- Distinguish from normal bone appearance or artifact

**NEGATIVE FINDINGS (CRITICAL):**
For surfaces examined and found normal, explicitly document:
- "MFC articular cartilage — Outerbridge 0, normal, smooth surface"
- "Surrounding cartilage rim — intact, good containment"
- "Subchondral bone — intact, no sclerosis or cyst formation"

**NORMAL ARTIFACTS — DO NOT FLAG AS PATHOLOGY:**
- Bone marrow fat globules after microfracture (expected)
- Bleeding from microfracture holes (desired outcome)
- Fluid turbidity during bone work (normal)
- Fibrin glue residue (expected with scaffold/membrane techniques)

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal variant or artifact, err on the side of NOT including it.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "articular_cartilage",
      "location": "weight-bearing medial femoral condyle",
      "outerbridge_grade": "IV",
      "icrs_grade": "4",
      "size": "20mm x 15mm",
      "containment": "contained",
      "subchondral_bone": "sclerotic",
      "description": "Full-thickness cartilage defect on weight-bearing MFC with exposed sclerotic subchondral bone, well-contained by surrounding cartilage rim",
      "timestamp_first_seen": "HH:MM:SS or video position",
      "reasoning": "Clear exposed bone with sclerotic appearance, surrounded by intact cartilage rim"
    }}
  ],
  "negative_findings": [
    "LFC articular cartilage — Outerbridge 0, normal smooth surface",
    "Trochlear cartilage — intact, no lesions",
    "Subchondral bone at donor site — intact post-harvest"
  ],
  "rejected_detections": [
    {{"video_range": "00:06:00-00:07:00", "reason": "Fluid turbidity from bone work, not a lesion"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a cartilage restoration video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING CARTILAGE RESTORATION INTERVENTIONS**

**Microfracture (marrow stimulation):**
Awl or pick creates holes in exposed subchondral bone plate. You see: lesion debridement to stable rim → calcified cartilage layer removal → awl/pick penetrating bone → marrow elements (blood/fat droplets) oozing from holes → holes spaced 3-4mm apart. Post-procedure: "super clot" formation encouraged by draining joint fluid.

**OATS / Mosaicplasty (osteochondral autograft transfer):**
Cylindrical osteochondral plugs harvested from non-weight-bearing donor site and transferred to defect. You see: recipient site preparation with sizing guide → coring of recipient hole → donor site harvest (lateral trochlear ridge, femoral condyle periphery) → graft insertion and tamping → surface congruency check. Multiple plugs for mosaicplasty.

**OCA (osteochondral allograft transplantation):**
Pre-sized allograft plug or shell transplanted into defect. You see: recipient site preparation → sizing/depth gauging → graft trimming to match → press-fit or fixation (bioabsorbable pins/screws) → congruency and stability assessment.

**ACI / MACI (autologous chondrocyte implantation, matrix-assisted):**
Second-stage procedure — cultured chondrocytes applied under periosteal flap (ACI) or on collagen membrane (MACI). You see: lesion debridement to stable rim → periosteal flap harvest and suturing (ACI) or membrane trimming (MACI) → fibrin glue seal → watertight closure verification.

**BioCartilage / Scaffold-Augmented Microfracture:**
Microfracture + scaffold application. You see: standard microfracture performed → dehydrated micronized allograft cartilage or scaffold placed over microfracture bed → fibrin glue applied to seal and secure scaffold.

**DeNovo NT (particulated juvenile cartilage):**
Minced juvenile allograft cartilage applied to prepared defect. You see: lesion debridement → thin fibrin glue layer → particulated cartilage tissue distributed evenly → additional fibrin glue seal.

**Chondroplasty (debridement/smoothing):**
Shaver or curette smooths irregular cartilage. You see: unstable cartilage flaps removed → fibrillated surface smoothed → stable rim created.

**Drilling (retrograde/antegrade for subchondral cysts):**
Drill addresses subchondral pathology. You see: fluoroscopic or arthroscopic guidance → drill penetrating bone targeting cyst → bone grafting of cyst cavity (optional).

**CRITICAL DISTINCTION:**
- Diagnostic probing (touching/testing a surface with a probe) is NOT an intervention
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

**CRITICAL: Account for ALL tier detections — do not silently omit any.** If you cannot verify a detection, include it in unverified_detections with your observation.

---

Respond with JSON:
{{
  "interventions": [
    {{
      "id": "I1",
      "tier_detection_verified": true,
      "finding_id": "F1 or null",
      "technique": "microfracture",
      "details": "Microfracture of weight-bearing MFC lesion — 8 holes at 3-4mm spacing with good marrow ooze",
      "graft_assessment": {{
        "seating": null,
        "congruency": null,
        "stability": null,
        "fixation": null
      }},
      "instruments_used": ["microfracture awl", "curette"],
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a cartilage restoration video to assess procedure completeness and standard of care.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess procedure completeness, graft/implant quality, standard of care compliance, positioning, and perioperative data.

**1. Procedure Completeness:**
For cartilage restoration procedures, the following steps should be documented:
- Diagnostic arthroscopy of all compartments BEFORE intervention
- Lesion identification, measurement, and characterization
- Lesion preparation (debridement to stable rim, calcified cartilage removal)
- Intervention-specific steps completed
- Final assessment (graft seating, stability, congruency, seal integrity)

**2. Graft/Implant Quality Assessment (if applicable):**
- OATS/OCA: Graft flush with surrounding cartilage? Surface congruency? Stable on probing?
- ACI/MACI: Membrane/periosteal seal watertight? Coverage complete?
- BioCartilage/scaffold: Evenly distributed? Fibrin glue seal intact?
- DeNovo NT: Tissue evenly distributed? Fibrin seal intact?

**3. Standard of Care Verification:**
- Was diagnostic arthroscopy performed BEFORE intervention?
- Was the lesion properly characterized (size, grade, containment)?
- Was the calcified cartilage layer addressed (for microfracture)?
- Was graft seating verified (for OATS/OCA)?
- Was seal integrity assessed (for ACI/MACI/BioCartilage/DeNovo)?

**4. Positioning and Setup:**
- Patient position (supine, lateral decubitus, prone)
- Extremity positioning (leg holder, foot of table, traction)
- Tourniquet presence and location

**5. Perioperative Data:**
- Tourniquet time estimation from procedure timestamps
- EBL estimation from fluid clarity assessment

**6. Visualization Quality:**
- Fluid clarity assessment
- Camera/scope quality
- Documentation adequate?

**CRITICAL:** Only report what you actually observe. Do not assume steps were completed if not visible in the video.

Respond with JSON:
{{
  "procedure_completeness": {{
    "diagnostic_arthroscopy": {{"completed": true, "confidence": "high"}},
    "lesion_identified": {{"completed": true, "confidence": "high"}},
    "lesion_measured": {{"completed": true, "confidence": "medium"}},
    "lesion_prepared": {{"completed": true, "confidence": "high"}},
    "intervention_completed": {{"completed": true, "confidence": "high"}},
    "final_assessment": {{"completed": true, "confidence": "medium"}}
  }},
  "graft_implant_quality": {{
    "technique": "microfracture or oats or oca or aci or maci or biocartilage or denovo_nt or chondroplasty or drilling",
    "seating": "flush / slightly proud / recessed / n/a",
    "congruency": "good / acceptable / poor / n/a",
    "stability": "stable / questionable / unstable / n/a",
    "seal_integrity": "watertight / partial / incomplete / n/a",
    "coverage": "complete / partial / incomplete / n/a"
  }},
  "standard_of_care": {{
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "string",
    "lesion_properly_characterized": true,
    "lesion_properly_characterized_justification": "string",
    "appropriate_technique_for_lesion": true,
    "appropriate_technique_for_lesion_justification": "string",
    "graft_seating_verified": true,
    "graft_seating_verified_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg holder",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "60 minutes",
    "ebl_estimate": "minimal — fluid clear throughout",
    "procedure_start": "HH:MM:SS",
    "procedure_end": "HH:MM:SS"
  }},
  "visualization_quality": {{
    "fluid_clarity": "good",
    "camera_quality": "adequate",
    "documentation_adequate": true
  }}
}}"""

# Flag to enable multi-pass synthesis
MULTIPASS_SYNTHESIS_ENABLED = True

# Flag to enable full reconciliation pass (runs after multipass)
RECONCILIATION_ENABLED = True

# ============================================================================
# Reconciliation Prompt — Focused verification of findings & interventions
# ============================================================================

RECONCILIATION_PROMPT = """You are the final verification step for cartilage restoration procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

**VIDEO:** {video_duration_formatted}

**TIMESTAMP GUIDANCE:**
- Video position (e.g., "11:30") = 11 minutes 30 seconds from START of video file
- Use video position to seek to verify findings

---

**FINDINGS TO VERIFY**

The following findings were detected by our analysis pipeline. Verify each one by seeking to its video position.

**Lesion Findings:**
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
- Cartilage defect: Confirm Outerbridge grade by visual depth assessment. Is bone exposed (IV) or just fibrillation (II)?
- Size: Does the estimate seem accurate relative to instrument/anatomy references?
- Containment: Is the lesion surrounded by healthy cartilage rim (contained) or does it extend to an edge (uncontained)?
- Subchondral bone: Intact, sclerotic (white/dense), cystic (cavitation)?
- OCD: Is there bone involvement? Fragment stability?

**Intervention verification:**
- Did the intervention actually complete?
- Microfracture: Were holes actually created? Marrow ooze present?
- OATS/OCA: Was graft seated? Flush or proud? Stable?
- ACI/MACI: Was membrane/periosteum placed? Seal watertight?
- BioCartilage/DeNovo: Was scaffold/tissue applied? Fibrin seal intact?
- Chondroplasty: Was stable rim achieved? Surface smoothed?

**Negative findings verification:**
- For structures claimed as normal, do they indeed appear normal?

**Normal artifacts — DO NOT flag as abnormal:**
- Bone marrow fat globules post-microfracture (expected)
- Bleeding from microfracture holes (desired)
- Fluid turbidity during bone work (normal)
- Fibrin glue residue (expected)

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a finding is real but details are slightly off (e.g., grade III vs IV), INCLUDE it with corrected details
- Only REJECT if the finding genuinely does not exist

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE (Cartilage Restoration):**
- 29879: Arthroscopy, knee, surgical; abrasion arthroplasty (includes microfracture)
- 29866: Arthroscopy, knee, surgical; osteochondral autograft (OATS)
- 29867: Arthroscopy, knee, surgical; osteochondral allograft
- 27415: Osteochondral allograft, knee (open)
- 27416: Osteochondral autograft, knee (open)
- 27412: Autologous chondrocyte implantation (ACI/MACI)
- 29877: Arthroscopy, knee, surgical; debridement/shaving of articular cartilage (chondroplasty)
- 29897: Arthroscopy, ankle, surgical; debridement, limited
- 29898: Arthroscopy, ankle, surgical; debridement, extensive
- ICD-10: M17.x (knee OA), M93.2x (OCD), M94.2x (chondromalacia)

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "articular_cartilage",
      "location": "weight-bearing medial femoral condyle",
      "outerbridge_grade": "IV",
      "icrs_grade": "4",
      "size": "20mm x 15mm",
      "containment": "contained",
      "subchondral_bone": "sclerotic",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "microfracture",
      "details": "8 microfracture holes at 3-4mm spacing with good marrow ooze",
      "graft_assessment": {{
        "seating": null,
        "congruency": null,
        "stability": null,
        "fixation": null
      }},
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "LFC articular cartilage — Outerbridge 0, normal smooth surface",
    "Trochlear cartilage — intact, no lesions identified",
    "Patellar cartilage — Outerbridge I, mild softening only"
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
    "cpt_codes": [{{"code": "29879", "description": "Arthroscopy, knee, surgical; abrasion arthroplasty (microfracture)", "justification": "Microfracture of MFC lesion confirmed with 8 holes and marrow ooze"}}],
    "icd10_codes": [{{"code": "M93.261", "description": "Osteochondritis dissecans, right knee", "justification": "Full-thickness cartilage defect on weight-bearing MFC confirmed"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt — Clinical narrative from verified data
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a cartilage restoration procedure.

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
- Include: positioning/setup, diagnostic arthroscopy findings, lesion characterization (location, size, grade, containment), intervention performed, graft/implant assessment, negative findings, outcome
- Be specific about techniques (e.g., "microfracture with 8 holes at 3-4mm spacing" not just "cartilage surgery")
- Include lesion classification (Outerbridge/ICRS grade, size, containment)
- Explicitly state negative findings (e.g., "surrounding cartilage rim was intact with good containment")
- Include standard of care confirmation (diagnostic before intervention, graft seating verified)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**NORMAL ARTIFACTS — Do not report as complications:**
- Bone marrow fat globules post-microfracture (expected/desired)
- Bleeding from microfracture holes (desired outcome confirming bone penetration)
- Fluid turbidity during bone work (normal)

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Right knee arthroscopy with microfracture was performed with the patient supine in a leg holder with tourniquet on the upper thigh. Diagnostic arthroscopy revealed a complete examination of all compartments. A full-thickness cartilage defect (Outerbridge grade IV, ICRS 4) measuring approximately 20mm x 15mm was identified on the weight-bearing surface of the medial femoral condyle. The lesion was well-contained with an intact surrounding cartilage rim. Subchondral bone was mildly sclerotic. The calcified cartilage layer was curetted and 8 microfracture holes were created at 3-4mm intervals using an arthroscopic awl, with excellent marrow ooze and fat droplet production from each hole. The lateral femoral condyle, trochlea, and patella showed normal articular cartilage surfaces. The menisci were intact bilaterally. Tourniquet time was approximately 45 minutes with minimal estimated blood loss."

**BAD EXAMPLE:**
"Right knee arthroscopy. Cartilage defect found. Microfracture performed."

Respond with JSON:
{{
  "procedure_summary": "your clinical narrative here"
}}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation → Verification → Narrative)
# Replaces the 6-pass synthesis + merge chain with 1 video pass + 2 text passes
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a cartilage restoration procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, structures visible, positioning, lesion visibility
- Deep (60s windows): Detailed lesion characterization, Outerbridge/ICRS grading, procedure technique specifics
- Short (5min windows): Aggregated trends, lesion tracking, graft/implant tracking, cumulative negative findings
- Long (15min windows): Comprehensive summaries with findings, interventions, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- For each lesion: document location, size, Outerbridge grade, ICRS grade, containment, subchondral bone quality
- For each intervention: document technique, specifics (hole count, graft size, etc.), graft assessment
- Explicitly list ALL negative findings (structures examined and found normal)
- Distinguish normal artifacts (marrow fat globules, microfracture bleeding, fluid turbidity) from true safety concerns
- Include standard of care, positioning, perioperative data
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "structure": "articular_cartilage",
      "description": "Full-thickness cartilage defect on weight-bearing MFC",
      "location": "weight-bearing medial femoral condyle",
      "outerbridge_grade": "IV",
      "icrs_grade": "4",
      "size": "20mm x 15mm",
      "containment": "contained",
      "subchondral_bone": "sclerotic",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_3", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "microfracture",
      "details": "8 microfracture holes at 3-4mm spacing with good marrow ooze",
      "graft_assessment": {{
        "seating": null,
        "congruency": null,
        "stability": null,
        "fixation": null
      }},
      "instruments_used": ["microfracture awl", "curette"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_5", "long_1"]
    }}
  ],
  "negative_findings": [
    "LFC articular cartilage — Outerbridge 0, normal smooth surface",
    "Trochlear cartilage — intact, no lesions"
  ],
  "normal_artifacts": [
    "Bone marrow fat globules post-microfracture (expected)",
    "Bleeding from microfracture holes (desired)"
  ],
  "standard_of_care": {{
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "string",
    "lesion_properly_characterized": true,
    "lesion_properly_characterized_justification": "string",
    "all_compartments_inspected": true,
    "all_compartments_inspected_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string",
    "graft_seating_verified": true,
    "graft_seating_verified_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg holder",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "60 minutes",
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "instruments_detected": ["arthroscope", "probe", "curette", "microfracture awl"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "29879", "description": "Arthroscopy, knee, surgical; abrasion arthroplasty (microfracture)", "justification": "string"}}],
    "icd10_codes": [{{"code": "M93.261", "description": "Osteochondritis dissecans, right knee", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported Outerbridge III, Long_1 reported Outerbridge IV", "resolution": "Classified as grade IV per Long tier (more context, bone clearly exposed)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated cartilage restoration procedure report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe what is actually present
3. Either VERIFY (the finding exists) or REJECT (not seen / misidentified)
4. If verified but details need correction (e.g., grade III not IV, size off), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. Verify or reject — remember: instrument visibility is NOT intervention completion
4. For graft procedures: verify seating (flush/proud/recessed), stability, congruency

**LESION VERIFICATION CRITERIA:**
- Cartilage defect: Confirm Outerbridge grade by visual depth (bone exposed = IV, fibrillation = II)
- Size: Cross-reference with instrument references in the field
- Containment: Is healthy cartilage rim actually intact around the lesion?
- Subchondral bone: Intact vs sclerotic vs cystic — confirm visual appearance

**INTERVENTION VERIFICATION CRITERIA:**
- Microfracture: Holes actually created? Marrow ooze visible? Fat droplets?
- OATS/OCA: Graft inserted? Surface flush? Stable on probing?
- ACI/MACI: Membrane/periosteum sutured? Seal watertight? No leaks on irrigation?
- BioCartilage/scaffold: Material applied? Fibrin glue seal intact?
- DeNovo NT: Tissue distributed? Fibrin seal intact?
- Chondroplasty: Stable rim achieved? Surface smoothed?

**NORMAL ARTIFACTS — DO NOT REJECT findings due to:**
- Bone marrow fat globules (normal post-microfracture)
- Bleeding from holes (desired microfracture outcome)
- Fluid turbidity during bone work (normal)
- Fibrin glue residue (expected)

**NEGATIVE FINDINGS VERIFICATION:**
- For each claimed negative finding, confirm the surface was actually examined
- Remove any that weren't actually visualized in the video

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan the video for any significant findings NOT in the consolidated report
- Add any missed findings with new IDs (F_new1, etc.)

**BE CONSERVATIVE:** If unsure, reject. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "structure": "articular_cartilage",
      "description": "Full-thickness cartilage defect confirmed",
      "location": "weight-bearing medial femoral condyle",
      "outerbridge_grade": "IV",
      "icrs_grade": "4",
      "size": "20mm x 15mm",
      "containment": "contained",
      "subchondral_bone": "sclerotic",
      "timestamp": "MM:SS",
      "verification_note": "Clear exposed bone with sclerotic appearance, intact surrounding rim"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "microfracture",
      "details": "8 holes created at 3-4mm spacing with good marrow ooze",
      "graft_assessment": {{
        "seating": null,
        "congruency": null,
        "stability": null,
        "fixation": null
      }},
      "instruments_used": ["microfracture awl", "curette"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Awl penetrating bone confirmed, marrow elements oozing from holes"
    }}
  ],
  "verified_negative_findings": [
    "LFC articular cartilage — Outerbridge 0, normal smooth surface confirmed at 03:20",
    "Trochlear cartilage — intact, confirmed at 02:15"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "structure": "articular_cartilage",
      "description": "Outerbridge II softening on lateral tibial plateau",
      "location": "lateral_tibial_plateau",
      "outerbridge_grade": "II",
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
  "standard_of_care": {{
    "diagnostic_before_intervention": true,
    "diagnostic_before_intervention_justification": "string",
    "lesion_properly_characterized": true,
    "lesion_properly_characterized_justification": "string",
    "all_compartments_inspected": true,
    "all_compartments_inspected_justification": "string",
    "all_pathology_addressed": true,
    "all_pathology_addressed_justification": "string",
    "graft_seating_verified": true,
    "graft_seating_verified_justification": "string"
  }},
  "positioning": {{
    "patient_position": "supine",
    "extremity_setup": "leg holder",
    "tourniquet": "present, upper thigh"
  }},
  "perioperative": {{
    "tourniquet_time_estimate": "60 minutes",
    "ebl_estimate": "minimal",
    "procedure_start": "MM:SS",
    "procedure_end": "MM:SS"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "29879", "description": "Arthroscopy, knee, surgical; abrasion arthroplasty (microfracture)", "justification": "Verified microfracture of MFC lesion with 8 holes and marrow ooze"}}],
    "icd10_codes": [{{"code": "M93.261", "description": "Osteochondritis dissecans, right knee", "justification": "Full-thickness cartilage defect on weight-bearing MFC confirmed"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a cartilage restoration procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: positioning/setup, diagnostic arthroscopy findings, lesion characterization (location, size, Outerbridge/ICRS grade, containment, subchondral bone quality), intervention performed with specifics, graft/implant assessment if applicable, negative findings, outcome
- Be specific about techniques (e.g., "microfracture with 8 holes at 3-4mm spacing and excellent marrow ooze" not just "microfracture performed")
- Explicitly state negative findings (e.g., "surrounding cartilage rim was intact with good containment")
- Note normal artifacts as expected (e.g., "appropriate marrow ooze and fat droplet production confirmed")
- Include standard of care confirmation (diagnostic before intervention, graft seating verified if applicable)
- Include tourniquet time and EBL estimates if available
- Keep it concise but thorough — this should read like an operative note

**STANDARD OF CARE SECTION:**
The summary MUST confirm:
1. Diagnostic arthroscopy was completed before intervention
2. Lesion was properly characterized (size, grade, containment)
3. All identified pathology was addressed (or note why not)
4. Graft seating/seal integrity verified (if applicable)

**NEGATIVE FINDINGS (CRITICAL):**
The summary MUST explicitly state which structures were examined and found normal.

**NORMAL ARTIFACTS — Report as expected, not complications:**
- Bone marrow fat globules post-microfracture = expected/desired
- Bleeding from microfracture holes = desired, confirms bone penetration
- Fluid turbidity during bone work = normal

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (e.g., microfracture, OATS/mosaicplasty, OCA, ACI/MACI, BioCartilage, DeNovo NT, chondroplasty, drilling)"},
        "joint_and_region": {"type": "STRING", "description": "Joint and surface treated (e.g., right knee MFC, left ankle talar dome)"},
        "procedure_phases": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "phase_name": {"type": "STRING"},
                    "start_time": {"type": "STRING"},
                    "end_time": {"type": "STRING"},
                    "key_actions": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "anatomical_surface": {"type": "STRING", "description": "Joint surface being addressed"},
                },
                "required": ["phase_name", "start_time", "end_time"],
            },
        },
        "lesion_characterization": {
            "type": "ARRAY",
            "description": "All cartilage lesions identified with detailed characterization",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Finding ID (F1, F2, etc.)"},
                    "location": {"type": "STRING", "description": "Specific surface (e.g., weight-bearing MFC, central trochlea, talar dome)"},
                    "size": {"type": "STRING", "description": "Length x width in mm (e.g., 20mm x 15mm)"},
                    "outerbridge_grade": {"type": "STRING", "description": "Outerbridge grade I-IV"},
                    "icrs_grade": {"type": "STRING", "description": "ICRS grade 0-4"},
                    "depth": {"type": "STRING", "description": "Depth estimate (partial thickness, full thickness, to subchondral bone)"},
                    "containment": {"type": "STRING", "description": "contained, uncontained, or shoulder_lesion"},
                    "subchondral_bone": {"type": "STRING", "description": "intact, sclerotic, cystic, edematous"},
                    "description": {"type": "STRING", "description": "Full narrative description"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["location", "description"],
            },
        },
        "findings": {
            "type": "ARRAY",
            "description": "All pathology findings including non-cartilage findings",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Finding ID (F1, F2, etc.)"},
                    "structure": {"type": "STRING", "description": "Anatomical structure"},
                    "description": {"type": "STRING", "description": "Detailed finding description"},
                    "location": {"type": "STRING", "description": "Specific anatomical location"},
                    "classification": {
                        "type": "OBJECT",
                        "description": "Pathology classification details",
                        "properties": {
                            "type": {"type": "STRING", "description": "e.g., full_thickness_defect, ocd_lesion, chondromalacia"},
                            "grade": {"type": "STRING", "description": "Outerbridge I-IV or ICRS 0-4"},
                            "containment": {"type": "STRING", "description": "contained, uncontained"},
                        },
                    },
                    "size": {"type": "STRING", "description": "Size description (e.g., 20mm x 15mm)"},
                    "timestamp": {"type": "STRING"},
                },
                "required": ["description", "location"],
            },
        },
        "negative_findings": {
            "type": "ARRAY",
            "description": "Structures and surfaces examined and found normal — REQUIRED for complete documentation",
            "items": {"type": "STRING"},
        },
        "techniques_performed": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING", "description": "Intervention ID (I1, I2, etc.)"},
                    "name": {"type": "STRING"},
                    "finding_id": {"type": "STRING", "description": "Links to finding (F1, F2, etc.)"},
                    "technique": {"type": "STRING", "description": "microfracture, oats, oca, aci, maci, biocartilage, denovo_nt, chondroplasty, drilling"},
                    "location": {"type": "STRING"},
                    "details": {"type": "STRING"},
                    "graft_assessment": {
                        "type": "OBJECT",
                        "description": "Graft/implant quality assessment (for graft-based procedures)",
                        "properties": {
                            "seating": {"type": "STRING", "description": "flush, proud, recessed"},
                            "congruency": {"type": "STRING", "description": "good, acceptable, poor"},
                            "stability": {"type": "STRING", "description": "stable, questionable, unstable"},
                            "fixation": {"type": "STRING", "description": "Fixation method used"},
                            "seal_integrity": {"type": "STRING", "description": "watertight, partial, incomplete (for membrane/scaffold procedures)"},
                        },
                    },
                    "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "timestamp_start": {"type": "STRING"},
                    "timestamp_end": {"type": "STRING"},
                },
                "required": ["name"],
            },
        },
        "instruments_used": {"type": "ARRAY", "items": {"type": "STRING"}},
        "implants_devices": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "name": {"type": "STRING"},
                    "manufacturer": {"type": "STRING"},
                    "size": {"type": "STRING", "description": "e.g., 8mm core, 15mm diameter allograft"},
                    "quantity": {"type": "INTEGER"},
                },
                "required": ["name"],
            },
        },
        "standard_of_care_confirmation": {
            "type": "OBJECT",
            "description": "Verification that standard of care was met",
            "properties": {
                "diagnostic_before_intervention": {"type": "BOOLEAN"},
                "diagnostic_before_intervention_justification": {"type": "STRING"},
                "lesion_properly_characterized": {"type": "BOOLEAN"},
                "lesion_properly_characterized_justification": {"type": "STRING"},
                "all_compartments_inspected": {"type": "BOOLEAN"},
                "all_compartments_inspected_justification": {"type": "STRING"},
                "all_pathology_addressed": {"type": "BOOLEAN"},
                "all_pathology_addressed_justification": {"type": "STRING"},
                "graft_seating_verified": {"type": "BOOLEAN"},
                "graft_seating_verified_justification": {"type": "STRING"},
            },
        },
        "positioning": {
            "type": "OBJECT",
            "description": "Patient positioning and setup",
            "properties": {
                "patient_position": {"type": "STRING"},
                "extremity_setup": {"type": "STRING"},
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
        "normal_artifacts": {
            "type": "ARRAY",
            "description": "Expected/normal findings that should not be flagged as complications (e.g., marrow fat globules, microfracture bleeding)",
            "items": {"type": "STRING"},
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
                "modifiers": {"type": "ARRAY", "items": {"type": "STRING"}},
            },
            "required": ["cpt_codes", "icd10_codes"],
        },
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure including lesion characterization, technique specifics, negative findings, and standard of care confirmation"},
        "operative_attestation": {"type": "STRING", "description": "Placeholder for surgeon-customizable attestation language"},
        "complications": {"type": "ARRAY", "items": {"type": "STRING"}},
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
