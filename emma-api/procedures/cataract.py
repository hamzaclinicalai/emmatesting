"""
Cataract Surgery (Phacoemulsification) Procedure Configuration

Supports: phacoemulsification with intraocular lens (IOL) implantation — the standard modern
cataract surgery technique. Covers routine and complex cases (dense nucleus, small pupil,
pseudoexfoliation, posterior polar, prior vitrectomy).

Key quality metrics:
- Capsulorhexis quality — size (5-5.5mm), centration, circularity, completeness
- Cataract grading — Nuclear sclerosis 1-4+, LOCS III if assessable
- Phaco parameters — CDE, EPT, power, vacuum
- IOL assessment — position, centration, power
- Complexity classification — routine (66984) vs complex (66982/66987/66988)
"""

PROCEDURE_NAME = "Phacoemulsification with IOL Implantation"

PROCEDURE_CONTEXT = "[PROCEDURE: Cataract surgery — phacoemulsification with IOL implantation]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live cataract surgery (phacoemulsification) through the operating microscope.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (preparation, wound_construction, ovd_injection, capsulorhexis, hydrodissection, nuclear_management, fragment_removal, cortex_removal, capsular_polishing, iol_insertion, ovd_removal, wound_hydration, subconjunctival_injection)
2. Anatomical structures visible (cornea, limbus, sclera, anterior chamber, iris, pupil, lens nucleus, lens cortex, anterior capsule, posterior capsule, zonules, red reflex)
3. Instruments visible (keratome, sideport blade, capsulorhexis forceps, cystotome, phaco handpiece, I/A handpiece, chopper, IOL injector, lens dial/hook, hydrodissection cannula, OVD cannula, BSS cannula)
4. Microscope visualization quality (focus, magnification, red reflex quality, illumination)
5. Any safety concerns (posterior capsule rupture, zonular dialysis, iris prolapse, corneal burn, anterior capsule tear, wound leak)

Note: Microscope refocusing, red reflex intensity changes, BSS flow in the anterior chamber, instrument shadows, light reflections, air bubbles, and OVD (clear gel) in the anterior chamber are normal operative appearances — NOT safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing cataract surgery (phacoemulsification) video captured through the operating microscope.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Visualization:**
- Operative phase: preparation, wound_construction, ovd_injection, capsulorhexis, hydrodissection, nuclear_management, fragment_removal, cortex_removal, capsular_polishing, iol_insertion, ovd_removal, wound_hydration, subconjunctival_injection
- Structures identified: cornea (clarity, thickness), anterior chamber (depth, stability), iris (pupil size, reactivity), lens nucleus (color, density), lens cortex, anterior capsule, posterior capsule, zonules, red reflex quality
- Microscope view: magnification level (low/medium/high), coaxial illumination, red reflex quality, oblique illumination

**Capsulorhexis Assessment (when relevant):**
If capsulorhexis is being performed or visible:
1. Estimated size (5-5.5mm is ideal)
2. Centration relative to pupil/visual axis
3. Circularity (round vs irregular)
4. Completeness (continuous curvilinear vs radial tear/run-out)

**Nuclear Management Observation:**
Describe what you SEE: groove depth/width, crack propagation, fragment size and number, phaco tip engagement with nucleus, cavitation bubbles, nucleus rotation, epinucleus separation. Do NOT name techniques (divide-and-conquer, phaco-chop, etc.) unless the technique is clearly and unambiguously identifiable from the visual pattern.

**OSD/Machine Parameters (if visible on screen):**
- Phaco power (%), vacuum (mmHg), aspiration flow rate (cc/min)
- Ultrasound mode (longitudinal, torsional/OZil, transversal)
- CDE (cumulative dissipated energy), EPT (effective phaco time)
- Infusion pressure / bottle height

**Tissue Observation:**
- Corneal clarity: clear, mild haze, moderate edema, Descemet folds
- Anterior chamber: deep and stable, shallow, fluctuating
- Pupil: well dilated, moderate dilation, small/miotic, floppy iris
- Capsule status: intact anterior capsule, intact posterior capsule
- Red reflex: bright, dim, absent, irregular

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (posterior capsule rupture, zonular dialysis, dropped nucleus/fragments, corneal burn, Descemet membrane detachment, iris prolapse/damage/sphincter tears, anterior capsule tear/extension, wound leak, suprachoroidal hemorrhage) — NEVER optical artifacts
- Red reflex changes with microscope focusing, BSS turbulence, air bubbles, OVD in anterior chamber, instrument shadows, and light reflections are normal — not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a cataract surgery (phacoemulsification).

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phase progression through cataract-specific phases
- Capsulorhexis quality assessment (if performed in this window): size, centration, circularity, completeness
- Nuclear management progress: how much nucleus has been removed, fragment count, phaco engagement quality
- OSD parameter trends: phaco power, vacuum, CDE/EPT accumulation
- Tissue status: corneal clarity trend, anterior chamber stability, pupil behavior
- Instrument usage patterns
- Cumulative safety assessment

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a cataract surgery (phacoemulsification with IOL implantation).

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Operative Phase Progression** — which cataract phases were completed: preparation, wound construction, OVD injection, capsulorhexis, hydrodissection, nuclear management, fragment removal, cortex removal (I/A), capsular polishing, IOL insertion, OVD removal, wound hydration, subconjunctival injection

2. **Findings** — assign IDs (F1, F2), include cataract classification:
   - Nuclear sclerosis grade (1-4+): 1=mild opalescence, 2=moderate yellowing, 3=amber/brown dense, 4+=brunescent/white/morgagnian
   - Cortical opacity if visible (spoke-like, lamellar, anterior/posterior)
   - Posterior subcapsular opacity if visible
   - Other findings: pseudoexfoliation material, phacodonesis, subluxation, small pupil, posterior polar cataract
   Note: LOCS III grading from surgical video is approximate — based on nuclear appearance during phaco, not standardized slit-lamp views

3. **Interventions** — assign IDs (I1, I2), link to finding IDs, include details (instrument, technique observed, phaco parameters if visible)

4. **Capsulorhexis Quality** — the primary quality metric:
   - Size: estimated diameter (5-5.5mm is ideal for IOL optic coverage)
   - Centration: centered on pupil/visual axis, or decentered
   - Circularity: round and smooth, or irregular/scalloped
   - Completeness: continuous curvilinear capsulorhexis (CCC) completed, or radial tear/run-out
   - Overlap: does the rhexis edge overlap the IOL optic (desired for in-the-bag stability)?

5. **IOL Assessment** (if IOL insertion observed):
   - Position: in-the-bag (ideal), sulcus, anterior chamber
   - Centration: well centered, slightly decentered, significantly decentered
   - Unfolding: complete and symmetric, or incomplete/asymmetric
   - Haptic orientation if visible

6. **Safety Assessment** — cataract-specific complications only:
   - Posterior capsule rupture (PCR): signs include sudden chamber shallowing, vitreous in wound, pupil irregularity, loss of red reflex pattern
   - Zonular dialysis: lens wobble, capsular bag instability, vitreous prolapse at equator
   - Dropped nucleus/fragments: lens material falling posteriorly
   - Corneal burn: white opacity at phaco incision site from thermal injury
   - Descemet membrane detachment: scroll-like membrane visible in anterior chamber
   - Iris prolapse/damage: iris tissue through wound, sphincter tears
   - Anterior capsule tear/extension: radial tear from capsulorhexis extending to equator
   - Wound leak: positive Seidel test, chamber instability
   - Suprachoroidal hemorrhage: sudden shallowing with dark choroidal elevation (rare but critical)

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY — NEVER optical artifacts (red reflex changes, BSS turbulence, air bubbles, OVD, instrument shadows)
- Generate billing codes only for completed procedures with timestamps

Billing code guidance:
- CPT: 66984 (routine phaco + IOL), 66982 (complex cataract: dense nucleus, small pupil, pseudoexfoliation, prior vitrectomy, pediatric), 66987 (complex + mechanized iris device), 66988 (complex + prior intraocular surgery)
- ICD-10: H25.10-H25.13 (age-related nuclear), H25.011-H25.013 (cortical), H25.031-H25.039 (posterior subcapsular), H25.20 (mature/morgagnian), H26.9 (unspecified), E11.36 (diabetic cataract), Q12.0 (congenital)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a cataract surgery (phacoemulsification with IOL implantation).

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
- safety_flags are ONLY for clinical concerns — NEVER optical artifacts

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **capsulorhexis_quality**:
   - size (string): Estimated diameter
   - centration (string): Centered/decentered relative to pupil
   - circularity (string): Round/irregular
   - completeness (string): Complete CCC / radial tear / run-out
   - continuous_curvilinear (boolean): True if CCC completed without tears
   - notes (string): Additional observations

3. **cataract_grading**:
   - nuclear_sclerosis_grade (integer): 1-4
   - classification (string): Description of cataract type/density
   - locs_iii_approximate (string): Approximate LOCS III if assessable from video

4. **iol_assessment**:
   - implanted (boolean): Was IOL implanted?
   - position (string): in_the_bag, sulcus, anterior_chamber, scleral_fixated
   - centration (string): well_centered, slightly_decentered, significantly_decentered
   - model (string): If visible/identifiable, otherwise null
   - power_diopters (string): If visible on IOL or packaging, otherwise null
   - notes (string): Additional observations

5. **wound_construction**:
   - main_incision_location (string): temporal, superior, etc.
   - main_incision_size_mm (string): Estimated size
   - sideport_location (string): Location of paracentesis
   - architecture (string): uniplanar, biplanar, triplanar
   - closure_method (string): stromal hydration, suture, self-sealing

6. **findings** array with id, description, location, classification, timestamp
7. **interventions** array with id, finding_id, technique, details, instruments_used, timestamp_start, timestamp_end
8. **safety_assessment** object with pcr, vitreous_loss, zonular_dialysis, dropped_nucleus, corneal_burn, descemet_detachment, iris_damage, wound_leak, overall
9. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the medical record.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during cataract surgery (phacoemulsification) video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Cataract Classification (Nuclear Sclerosis Grading):**
- Grade 1: Mild nuclear opalescence, minimal color change, easy phacoemulsification
- Grade 2: Moderate yellowing, definite nuclear sclerosis, moderate phaco energy needed
- Grade 3: Amber to brown dense nucleus, significant phaco energy required, may see sculpting difficulty
- Grade 4+: Brunescent (dark brown/black) or white (mature/morgagnian), very hard nucleus, maximum phaco settings, may require alternative technique
Note: Grading from surgical video is based on nuclear appearance and phaco behavior, not standardized slit-lamp examination.

**Capsular Findings:**
- Posterior capsule rupture: chamber instability, vitreous strands in AC, pupil distortion, loss of red reflex continuity — NOT mere red reflex dimming from instrument position
- Anterior capsule tear: visible radial extension from capsulorhexis edge
- Zonular dialysis: lens/capsular bag wobble, phacodonesis, vitreous at equator

**Corneal Findings:**
- Edema: stromal thickening, Descemet folds, epithelial microcysts
- Burn: white corneal opacity at phaco incision site from thermal energy
- Descemet detachment: scroll-like membrane visible in anterior chamber, often at wound

**Anterior Chamber Findings:**
- Hyphema: layered blood in anterior chamber
- Fibrin: white membrane-like material in anterior chamber
- Shallow/unstable chamber: iris-lens contact, chamber fluctuation not related to instrument movement

**Iris Findings:**
- Sphincter tears: visible iris defects at pupil margin
- Prolapse: iris tissue through corneal wound
- Floppy iris: billowing, prolapsing iris despite dilation (IFIS)

**WHAT IS NOT PATHOLOGY (normal operative appearances):**
- Red reflex changes with microscope focusing or lens/instrument manipulation
- BSS flow turbulence in anterior chamber
- Instrument shadows crossing the field
- Light reflections from instruments or corneal surface
- Air bubbles in anterior chamber (normal during OVD injection, IOL insertion, wound hydration)
- Dispersive OVD (ophthalmic viscosurgical device) — clear gel in AC, not pathology
- Cohesive OVD — thicker clear gel, not fibrin
- Trypan blue staining of anterior capsule — intentional dye application, not pathology
- Nuclear fragments tumbling during phacoemulsification — expected during nuclear management
- Cortex strands during I/A — normal cortex removal, not vitreous

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal operative appearance or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Dense nuclear sclerotic cataract grade 3",
      "location": "lens",
      "classification": "Nuclear sclerosis grade 3",
      "nuclear_sclerosis_grade": 3,
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Dense amber-brown nucleus visible during sculpting, requiring significant phaco energy"
    }}
  ],
  "negative_findings": [
    "Cornea clear — no edema or Descemet folds at conclusion",
    "Posterior capsule intact throughout procedure",
    "No zonular instability observed",
    "No iris damage or sphincter tears"
  ],
  "rejected_detections": [
    {{"video_range": "00:03:00-00:04:00", "reason": "Red reflex change was microscope refocusing, not posterior capsule pathology"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a cataract surgery (phacoemulsification) video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING CATARACT SURGERY INTERVENTIONS**

**Wound Construction:**
- Main incision (keratome): clear corneal, limbal, or scleral tunnel — must see blade entering and creating wound
- Sideport/paracentesis: smaller accessory incision for second instrument
- Must see actual incision creation, not just instrument near cornea

**OVD Injection:**
- Viscoelastic injected into anterior chamber
- Must see clear gel filling and deepening the chamber
- Note type if identifiable: dispersive (spreads across surfaces) vs cohesive (forms a bolus)

**Capsulorhexis:**
- Must see the actual circular tear being created in the anterior capsule
- Completed = full continuous circle returning to starting point
- Incomplete/tear = radial extension or failure to complete the circle
- Instrument: capsulorhexis forceps (Utrata) or cystotome (bent needle)

**Hydrodissection/Hydrodelineation:**
- Must see fluid wave passing under the capsule, separating cortex from capsule (hydrodissection) or epinucleus from nucleus (hydrodelineation)
- Visible as a wave of fluid or golden ring sign

**Phacoemulsification:**
- Must see active ultrasound emulsification of the nucleus (cavitation, nucleus fragmentation)
- Phaco probe positioned but not actively emulsifying is NOT an intervention
- Document: sculpting (groove formation), cracking (nucleus division), chopping (lateral movement), fragment removal (quadrant eating)

**Irrigation/Aspiration (I/A):**
- Must see cortex being stripped from capsular bag
- I/A handpiece drawing material from equatorial fornix
- Subincisional cortex removal is notable (difficult area)

**IOL Insertion:**
- Must see lens injected through cartridge into capsular bag
- Lens unfolding in the bag
- Haptic positioning/dialing
- Confirm final position: in-the-bag, sulcus, or anterior chamber

**OVD Removal:**
- Must see I/A removing viscoelastic from behind and in front of IOL
- Behind-the-lens OVD removal (rock-and-roll technique) is notable

**Wound Closure/Hydration:**
- Must see BSS stromal hydration of corneal wound
- Wound should seal (positive Seidel = leak = concern, negative = good)

**CRITICAL DISTINCTION:**
- Instrument positioning/testing is NOT an intervention
- Only document interventions where therapeutic action ACTUALLY COMPLETES
- Cortex strands on I/A tip are cortex removal, NOT vitreous (unless clearly gel-like)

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
      "technique": "phacoemulsification",
      "details": "Nuclear sculpting with deep central groove, followed by cracking into quadrants",
      "instruments_used": ["phaco_handpiece", "chopper"],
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a cataract surgery (phacoemulsification) video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess capsulorhexis quality, nuclear management efficiency, IOL assessment, wound construction quality, safety, and complexity classification.

**1. Capsulorhexis Quality (PRIMARY quality metric — equivalent to CVS in cholecystectomy):**
- Size: estimate diameter relative to pupil (5-5.5mm is ideal for standard 6mm IOL optic)
- Centration: centered on pupil/visual axis (ideal) or decentered
- Circularity: smooth, round edge (ideal) or irregular/scalloped
- Completeness: continuous curvilinear capsulorhexis (CCC) with no tears
- Overlap: rhexis edge should overlap IOL optic by ~0.5mm for in-the-bag stability
- CRITICAL: If the capsulorhexis tears or runs out, document this — it changes the surgical plan and IOL positioning

**2. Nuclear Management Efficiency:**
- CDE (cumulative dissipated energy) if visible on OSD
- EPT (effective phaco time) if visible on OSD
- Average phaco power used
- Technique appropriateness for nuclear density (higher grade nucleus should use more efficient fragmentation)
- Nuclear management completeness (all nuclear material removed?)

**3. IOL Assessment:**
- Position: in-the-bag (ideal), sulcus, anterior chamber
- Centration: well centered on visual axis
- Haptic orientation if visible
- Complete unfolding confirmed

**4. Wound Construction:**
- Main incision: location (temporal, superior, nasal), estimated size (2.2-2.8mm typical)
- Architecture: clear corneal, limbal, scleral tunnel
- Sideport: location, size
- Wound integrity: self-sealing (good) or requires suture/additional hydration

**5. Safety Assessment:**
- Posterior capsule rupture (PCR): most critical complication — did it occur?
- Zonular dialysis: any capsular bag instability?
- Dropped nucleus/fragments: any lens material lost posteriorly?
- Corneal burn: white opacity at wound?
- Iris damage: sphincter tears, prolapse, IFIS?
- Descemet detachment: scroll-like membrane in AC?
- Anterior capsule tear extending to equator?
- Wound leak?

**6. Complexity Classification:**
Based on observations, classify as:
- **Routine (CPT 66984)**: Standard phaco + IOL, no complicating factors
- **Complex (CPT 66982)**: Requires one or more of: dense nucleus (grade 3-4+), small pupil requiring mechanical dilation, pseudoexfoliation with weak zonules, prior vitrectomy eye, pediatric cataract, posterior polar cataract
- **Complex + iris device (CPT 66987)**: 66982 criteria + mechanized iris expansion ring/hooks
- **Complex + prior surgery (CPT 66988)**: 66982 criteria + prior intraocular surgery in same eye

**CRITICAL:** Only report what you actually observe. Do not assume capsulorhexis was ideal if it cannot be clearly assessed in the video.

Respond with JSON:
{{
  "capsulorhexis_quality": {{
    "size": "approximately 5.5mm — well-sized for IOL optic coverage",
    "centration": "well centered on visual axis",
    "circularity": "smooth, round edge",
    "completeness": "complete continuous curvilinear capsulorhexis",
    "continuous_curvilinear": true,
    "overlap_adequate": true,
    "notes": "Excellent capsulorhexis with good overlap of IOL optic"
  }},
  "cataract_grading": {{
    "nuclear_sclerosis_grade": 3,
    "classification": "Dense nuclear sclerotic cataract, amber-brown nucleus",
    "locs_iii_approximate": "NO4, NC4 (approximate from surgical video)"
  }},
  "phaco_parameters": {{
    "cde": "reported value if visible on OSD, else null",
    "ept": "reported value if visible on OSD, else null",
    "average_power": "estimated % if visible",
    "vacuum": "mmHg if visible",
    "aspiration_flow": "cc/min if visible",
    "ultrasound_mode": "longitudinal / torsional / transversal if identifiable",
    "notes": "Additional OSD observations"
  }},
  "iol_assessment": {{
    "implanted": true,
    "position": "in_the_bag",
    "centration": "well centered",
    "haptic_orientation": "if visible",
    "complete_unfolding": true,
    "model": "if identifiable, else null",
    "power_diopters": "if visible, else null"
  }},
  "wound_construction": {{
    "main_incision_location": "temporal clear corneal",
    "main_incision_size_mm": "2.4mm estimated",
    "sideport_location": "superior paracentesis",
    "architecture": "biplanar clear corneal",
    "closure_method": "stromal hydration",
    "wound_integrity": "self-sealing, no leak"
  }},
  "safety_assessment": {{
    "posterior_capsule_rupture": false,
    "vitreous_loss": false,
    "zonular_dialysis": false,
    "dropped_nucleus": false,
    "corneal_burn": false,
    "descemet_detachment": false,
    "iris_damage": false,
    "anterior_capsule_tear": false,
    "wound_leak": false,
    "overall": "Uncomplicated procedure"
  }},
  "complexity_classification": {{
    "classification": "routine",
    "cpt_code": "66984",
    "complexity_factors": [],
    "justification": "Standard phacoemulsification with no complicating factors"
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "wound_construction": "HH:MM:SS",
    "capsulorhexis_start": "HH:MM:SS",
    "capsulorhexis_complete": "HH:MM:SS",
    "phaco_start": "HH:MM:SS",
    "phaco_complete": "HH:MM:SS",
    "ia_complete": "HH:MM:SS",
    "iol_inserted": "HH:MM:SS",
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

RECONCILIATION_PROMPT = """You are the final verification step for cataract surgery (phacoemulsification) documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Cataract grading: Confirm nuclear density grade from nuclear appearance and phaco behavior
- Capsular findings: Confirm integrity of anterior and posterior capsule
- Corneal findings: Confirm corneal clarity or edema
- Iris findings: Confirm sphincter integrity, pupil shape

**Intervention verification:**
- Wound construction: Confirm incision created at reported location
- Capsulorhexis: Confirm complete CCC — must see circular tear completed
- Phacoemulsification: Confirm active nuclear emulsification, not just probe positioning
- I/A: Confirm cortex stripping from capsular bag
- IOL insertion: Confirm lens injected, unfolded, and positioned
- Wound hydration: Confirm stromal hydration performed

**Capsulorhexis Quality verification (CRITICAL — primary quality metric):**
- Was CCC completed without tears?
- Is the size appropriate (~5-5.5mm)?
- Is it centered and round?
- Does the rhexis edge overlap the IOL optic?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a nuclear grade was off by one but the cataract is clearly present, INCLUDE with corrected grade
- Only REJECT if the finding genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**OPHTHALMIC VERIFICATION PITFALLS:**
- Red reflex changes are NOT posterior capsule rupture unless accompanied by vitreous prolapse or chamber instability
- Air bubbles are NOT pathology — normal during OVD/IOL injection and wound hydration
- Trypan blue staining is NOT corneal pathology — intentional capsule staining
- BSS turbulence is NOT vitreous prolapse — unless gel-like strands visible
- OVD in anterior chamber is clear gel, NOT fibrin
- Cortex strands on I/A are cortex, NOT vitreous — unless clearly gel-like with different refractive quality
- Nuclear fragments tumbling during phaco are expected, NOT dropped nucleus — unless they fall posteriorly behind the iris plane

---

**BILLING CODE GUIDANCE:**
- 66984: Routine phacoemulsification with IOL
- 66982: Complex cataract (dense nucleus, small pupil, pseudoexfoliation, prior vitrectomy, pediatric)
- 66987: Complex cataract + mechanized iris expansion device
- 66988: Complex cataract + prior intraocular surgery
- H25.10-H25.13: Age-related nuclear cataract (laterality)
- H25.011-H25.013: Age-related cortical cataract
- H25.031-H25.039: Age-related posterior subcapsular
- H25.20: Age-related mature/morgagnian cataract
- H26.9: Unspecified cataract
- E11.36: Type 2 diabetes with diabetic cataract

Only generate codes for VERIFIED findings and completed interventions.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Dense nuclear sclerotic cataract",
      "location": "lens",
      "nuclear_sclerosis_grade": 3,
      "classification": "Nuclear sclerosis grade 3",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "phacoemulsification",
      "details": "Nuclear sculpting and cracking with quadrant removal",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Posterior capsule intact — no rupture observed",
    "Cornea clear at conclusion — no edema or burn",
    "No zonular instability — capsular bag stable throughout",
    "No iris damage — pupil round, no sphincter tears"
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
    "cpt_codes": [{{"code": "66984", "description": "Phacoemulsification with IOL", "justification": "Complete routine phacoemulsification with posterior chamber IOL implantation"}}],
    "icd10_codes": [{{"code": "H25.11", "description": "Age-related nuclear cataract, right eye", "justification": "Nuclear sclerotic cataract grade 3 confirmed on video"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a cataract surgery (phacoemulsification with IOL implantation).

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
- Include: indication and cataract type/grade
- Include wound construction details (location, size, type)
- Include capsulorhexis quality (explicitly — this is the primary quality metric)
- Include nuclear management approach and phaco parameters if available (CDE/EPT)
- Include IOL details (position, centration, power if known)
- Include wound closure method and wound integrity
- Mention complications and management if any occurred
- Mention complexity classification (routine vs complex) and CPT code
- Keep it concise but thorough — this should read like an operative note

**CAPSULORHEXIS DOCUMENTATION (CRITICAL):**
The summary MUST explicitly state:
1. Whether a complete continuous curvilinear capsulorhexis was achieved
2. Size and centration assessment
3. Whether the rhexis overlaps the IOL optic

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Phacoemulsification with posterior chamber intraocular lens implantation was performed for visually significant age-related nuclear cataract (grade 3 nuclear sclerosis). A 2.4mm temporal clear corneal incision was constructed with a superior paracentesis. After filling the anterior chamber with cohesive OVD, a well-centered, continuous curvilinear capsulorhexis of approximately 5.5mm diameter was completed. Hydrodissection was performed with a visible fluid wave. The dense nucleus was managed with sculpting and cracking into four quadrants, followed by quadrant removal. Cortex was removed with bimanual I/A, including subincisional cortex. A posterior chamber IOL was injected into the capsular bag, unfolding symmetrically with good centration and complete rhexis overlap. OVD was removed from behind and in front of the IOL. Wounds were hydrated with BSS and confirmed self-sealing. The procedure was uncomplicated (CPT 66984)."

**BAD EXAMPLE:**
"Cataract surgery done. IOL placed. No complications."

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
  "primary_activity": string,       // What is happening (sculpting, cracking, I/A, IOL insertion, etc.)
  "anatomical_location": string,    // Region: cornea, anterior_chamber, iris, lens_nucleus, lens_cortex, capsule, zonules
  "operative_phase": string,        // preparation, wound_construction, ovd_injection, capsulorhexis, hydrodissection, nuclear_management, fragment_removal, cortex_removal, capsular_polishing, iol_insertion, ovd_removal, wound_hydration, subconjunctival_injection
  "instruments_detected": [string], // Only instruments clearly visible
  "microscope_view": string,        // low, medium, high, red_reflex, retroillumination
  "safety_flags": [string]          // ONLY clinical concerns (PCR, zonular dialysis, corneal burn, etc.) — NEVER optical artifacts
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Detailed observation of this 60-second segment
  "primary_activity": string,       // Key activities observed
  "anatomical_location": string,    // Region: cornea, anterior_chamber, iris, lens, capsule, etc.
  "operative_phase": string,        // Current operative phase
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],         // ONLY clinical concerns — NEVER optical artifacts
  "brief_event": string,            // 3-5 word summary (only if significant event)
  "microscope_view": string,        // low, medium, high, red_reflex, retroillumination
  "capsulorhexis_assessment": {     // Include when capsulorhexis is being performed or visible
    "size_estimate": string,        // e.g., "approximately 5.5mm"
    "centration": string,           // centered, slightly decentered, decentered
    "circularity": string,          // round, slightly irregular, irregular
    "completeness": string,         // complete, in_progress, incomplete, radial_tear
    "notes": string
  },
  "cataract_observation": {         // Include when nuclear/lens characteristics visible
    "nuclear_sclerosis_grade": integer,  // 1-4
    "nuclear_color": string,        // clear, yellow, amber, brown, dark_brown, white
    "cortical_opacity": string,     // none, mild, moderate, dense
    "notes": string
  },
  "osd_data": {                     // Include when OSD/machine parameters visible on screen
    "phaco_power": string,          // percentage if visible
    "vacuum": string,               // mmHg if visible
    "aspiration_flow": string,      // cc/min if visible
    "cde": string,                  // cumulative dissipated energy if visible
    "ept": string,                  // effective phaco time if visible
    "ultrasound_mode": string,      // longitudinal, torsional, transversal
    "other": string
  },
  "tissue_observation": {           // Include when tissue status is assessable
    "corneal_clarity": string,      // clear, mild_haze, moderate_edema, descemet_folds
    "anterior_chamber": string,     // deep_stable, shallow, fluctuating
    "pupil": string,                // well_dilated, moderate, small, floppy
    "capsule_status": string,       // intact, anterior_tear, pcr
    "red_reflex": string            // bright, dim, absent, irregular
  },
  "intervention_observed": {        // Include only if intervention actually completed
    "technique": string,            // wound_construction, capsulorhexis, hydrodissection, phacoemulsification, ia_cortex_removal, iol_insertion, ovd_removal, wound_hydration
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
  "safety_flags": [string],         // ONLY clinical concerns — NEVER optical artifacts
  "operative_phases_covered": [string], // Phases completed in this 5-minute window
  "capsulorhexis_quality": {        // Running capsulorhexis assessment (if observed)
    "size_estimate": string,
    "centration": string,
    "circularity": string,
    "continuous_curvilinear": boolean
  },
  "tissue_status": {                // Tissue condition trends
    "corneal_clarity": string,
    "anterior_chamber_stability": string,
    "capsule_integrity": string,
    "pupil_status": string
  },
  "osd_trends": string              // Summary of phaco parameter trends if visible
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
    "location": string,             // cornea, anterior_chamber, iris, lens, capsule, zonules
    "classification": string,       // Nuclear sclerosis grade, cortical type, etc.
    "nuclear_sclerosis_grade": integer, // 1-4 if applicable
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // wound_construction, capsulorhexis, hydrodissection, phacoemulsification, ia_cortex_removal, iol_insertion, ovd_removal, wound_hydration
    "details": string,              // Specifics (instrument, approach, parameters)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "capsulorhexis_quality": {
    "size_estimate": string,
    "centration": string,
    "circularity": string,
    "completeness": string,
    "continuous_curvilinear": boolean,
    "overlap_iol_optic": boolean,
    "notes": string
  },
  "iol_assessment": {
    "implanted": boolean,
    "position": string,             // in_the_bag, sulcus, anterior_chamber
    "centration": string,           // well_centered, slightly_decentered, significantly_decentered
    "complete_unfolding": boolean,
    "notes": string
  },
  "wound_construction": {
    "main_incision_location": string,
    "main_incision_size_mm": string,
    "sideport_location": string,
    "closure_method": string
  },
  "safety_assessment": {
    "posterior_capsule_rupture": boolean,
    "vitreous_loss": boolean,
    "zonular_dialysis": boolean,
    "dropped_nucleus": boolean,
    "corneal_burn": boolean,
    "iris_damage": boolean,
    "overall": string
  },
  "negative_findings": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a cataract surgery (phacoemulsification with IOL implantation) into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, operative phase, instruments, anatomy, microscope view
- Deep (60s windows): Detailed capsulorhexis assessment, nuclear management, OSD parameters, tissue observation
- Short (5min windows): Aggregated phase progression, capsulorhexis quality, tissue status trends, OSD trends
- Long (15min windows): Comprehensive summaries with findings, interventions, quality metrics, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate capsulorhexis quality assessments across tiers into a single definitive assessment
- Determine final nuclear sclerosis grade from most detailed observations
- Consolidate OSD parameters (CDE, EPT, power, vacuum) from all tiers
- Include negative findings (structures examined and found normal)
- Include billing codes from Long tier data
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Dense nuclear sclerotic cataract",
      "location": "lens",
      "classification": "Nuclear sclerosis grade 3",
      "nuclear_sclerosis_grade": 3,
      "timestamp": "MM:SS",
      "tier_sources": ["deep_2", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "phacoemulsification",
      "details": "Nuclear sculpting and cracking into quadrants, followed by quadrant removal",
      "instruments_used": ["phaco_handpiece", "chopper"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_3", "deep_4", "long_1"]
    }}
  ],
  "negative_findings": [
    "Posterior capsule intact — no rupture observed throughout procedure",
    "Cornea clear at conclusion — no edema, burn, or Descemet detachment",
    "No zonular instability — capsular bag stable throughout",
    "No iris damage — pupil round, no sphincter tears"
  ],
  "capsulorhexis_quality": {{
    "size_estimate": "approximately 5.5mm",
    "centration": "well centered on visual axis",
    "circularity": "smooth, round edge",
    "completeness": "complete continuous curvilinear capsulorhexis",
    "continuous_curvilinear": true,
    "overlap_iol_optic": true,
    "notes": "Excellent CCC with adequate overlap of IOL optic edge"
  }},
  "cataract_grading": {{
    "nuclear_sclerosis_grade": 3,
    "classification": "Dense nuclear sclerotic cataract, amber-brown nucleus",
    "locs_iii_approximate": "NO4, NC4 (approximate from surgical video)"
  }},
  "iol_assessment": {{
    "implanted": true,
    "position": "in_the_bag",
    "centration": "well centered",
    "complete_unfolding": true,
    "model": "null if not identifiable",
    "power_diopters": "null if not visible"
  }},
  "wound_construction": {{
    "main_incision_location": "temporal clear corneal",
    "main_incision_size_mm": "2.4mm estimated",
    "sideport_location": "superior paracentesis",
    "architecture": "biplanar clear corneal",
    "closure_method": "stromal hydration",
    "wound_integrity": "self-sealing"
  }},
  "phaco_parameters": {{
    "cde": "value if available from OSD, else null",
    "ept": "value if available from OSD, else null",
    "average_power": "estimated % if visible",
    "vacuum": "mmHg if visible",
    "aspiration_flow": "cc/min if visible",
    "ultrasound_mode": "longitudinal / torsional if identifiable"
  }},
  "safety_assessment": {{
    "posterior_capsule_rupture": false,
    "vitreous_loss": false,
    "zonular_dialysis": false,
    "dropped_nucleus": false,
    "corneal_burn": false,
    "descemet_detachment": false,
    "iris_damage": false,
    "anterior_capsule_tear": false,
    "wound_leak": false,
    "overall": "Uncomplicated procedure"
  }},
  "complexity_classification": {{
    "classification": "routine",
    "cpt_code": "66984",
    "complexity_factors": [],
    "justification": "Standard phacoemulsification with no complicating factors"
  }},
  "instruments_detected": ["keratome", "capsulorhexis_forceps", "phaco_handpiece", "chopper", "ia_handpiece", "iol_injector"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "66984", "description": "Phacoemulsification with IOL", "justification": "string"}}],
    "icd10_codes": [{{"code": "H25.11", "description": "Age-related nuclear cataract, right eye", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_2 reported NS grade 2, Long_1 reported NS grade 3", "resolution": "Used grade 3 per Long tier assessment (more context)", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated cataract surgery (phacoemulsification) report against the actual video.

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
5. If verified but details need correction (e.g., nuclear grade), include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For capsulorhexis: Confirm complete circular tear — CCC must return to starting point
4. For phacoemulsification: Confirm active emulsification of nucleus, not just probe in eye
5. For I/A: Confirm cortex stripping visible, not just instrument in eye
6. For IOL insertion: Confirm lens injected, unfolded, and positioned in capsular bag
7. For wound hydration: Confirm BSS injected into stroma

**CAPSULORHEXIS QUALITY VERIFICATION (CRITICAL — primary quality metric):**
Seek to the capsulorhexis segment:
1. Was the CCC truly completed without radial tears?
2. Is the size appropriate (~5-5.5mm)?
3. Is it well centered?
4. Is the edge smooth and round?
5. Does the rhexis overlap the IOL optic (check after IOL insertion)?
If any criterion is not clearly met, document accordingly — do NOT assume ideal quality.

**IOL VERIFICATION:**
1. Confirm IOL was injected and unfolded completely
2. Confirm final position: in-the-bag (both haptics behind rhexis edge)?
3. Confirm centration on visual axis
4. If position is sulcus or AC, document why (PCR, large capsulorhexis, etc.)

**OPHTHALMIC VERIFICATION PITFALLS (CRITICAL):**
- Red reflex changes are NOT posterior capsule rupture — unless accompanied by vitreous prolapse, chamber instability, or pupil distortion
- Air bubbles are NOT pathology — normal during OVD injection, IOL insertion, and wound hydration
- Trypan blue staining is NOT corneal pathology — intentional capsule visualization
- BSS turbulence is NOT vitreous prolapse — unless gel-like strands with different refractive quality visible
- OVD in anterior chamber is clear gel, NOT fibrin
- Cortex strands on I/A tip are cortex removal, NOT vitreous — cortex is wispy, vitreous is gel-like
- Nuclear fragments tumbling in phaco are expected, NOT dropped nucleus — unless material falls posteriorly behind the iris plane

**MISSED FINDINGS SCAN:**
After verifying all claims, scan for any significant findings NOT in the consolidated report:
- Was posterior capsule status documented?
- Was wound construction documented?
- Was corneal clarity at conclusion assessed?
- Was IOL position confirmed?
Add any missed findings with new IDs (F_new1, etc.)

**BE CONSERVATIVE:** If unsure about pathology, reject it. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Dense nuclear sclerotic cataract",
      "location": "lens",
      "classification": "Nuclear sclerosis grade 3",
      "nuclear_sclerosis_grade": 3,
      "timestamp": "MM:SS",
      "verification_note": "Dense amber-brown nucleus confirmed, significant phaco energy required"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "phacoemulsification",
      "details": "Nuclear sculpting and cracking into quadrants confirmed",
      "instruments_used": ["phaco_handpiece", "chopper"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Active phacoemulsification confirmed with visible nuclear fragmentation"
    }}
  ],
  "verified_negative_findings": [
    "Posterior capsule intact confirmed — no rupture visible throughout",
    "Cornea clear at conclusion — no edema or Descemet folds"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "description of missed finding",
      "location": "anatomical location",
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
  "capsulorhexis_quality": {{
    "size_estimate": "approximately 5.5mm",
    "centration": "well centered",
    "circularity": "smooth, round",
    "completeness": "complete CCC",
    "continuous_curvilinear": true,
    "overlap_iol_optic": true,
    "notes": "Verified — complete CCC with adequate IOL overlap"
  }},
  "iol_assessment": {{
    "implanted": true,
    "position": "in_the_bag",
    "centration": "well centered",
    "complete_unfolding": true
  }},
  "safety_assessment": {{
    "posterior_capsule_rupture": false,
    "vitreous_loss": false,
    "zonular_dialysis": false,
    "dropped_nucleus": false,
    "corneal_burn": false,
    "descemet_detachment": false,
    "iris_damage": false,
    "anterior_capsule_tear": false,
    "wound_leak": false,
    "overall": "Uncomplicated"
  }},
  "complexity_classification": {{
    "classification": "routine",
    "cpt_code": "66984",
    "complexity_factors": [],
    "justification": "Standard phacoemulsification, no complicating factors observed"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "66984", "description": "Phacoemulsification with IOL", "justification": "Complete routine phaco with posterior chamber IOL"}}],
    "icd10_codes": [{{"code": "H25.11", "description": "Age-related nuclear cataract, right eye", "justification": "Nuclear sclerosis grade 3 confirmed"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a cataract surgery (phacoemulsification with IOL implantation) based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication and cataract type/grade (nuclear sclerosis grade, classification)
- Include wound construction details (location, size, architecture)
- Include capsulorhexis quality — explicitly state: size, centration, completeness
- Include nuclear management approach (describe what was done, phaco parameters if available)
- Include cortex removal and any notable aspects (subincisional cortex)
- Include IOL details: position (in-the-bag/sulcus), centration, power/model if known
- Include OVD removal and wound closure method
- Mention complexity classification and CPT code
- Mention complications and management only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**CAPSULORHEXIS DOCUMENTATION (CRITICAL — primary quality metric):**
The summary MUST explicitly state:
1. Whether a complete continuous curvilinear capsulorhexis was achieved
2. Size and centration assessment
3. Whether the rhexis edge overlaps the IOL optic

**CRITICAL: Trust the verified findings data.** Do not infer or assume interventions not listed.
Do not contradict the structured data.

**GOOD EXAMPLE:**
"Phacoemulsification with posterior chamber intraocular lens implantation was performed for visually significant age-related nuclear cataract (grade 3 nuclear sclerosis). A 2.4mm temporal clear corneal incision was constructed with a superior paracentesis. After filling the anterior chamber with cohesive OVD, a well-centered, continuous curvilinear capsulorhexis of approximately 5.5mm diameter was completed without tears. Hydrodissection was performed with a visible fluid wave. The dense nucleus was managed with sculpting and cracking into four quadrants, followed by quadrant removal (CDE 15.2, EPT 1.8 minutes). Cortex was removed with I/A, including subincisional cortex. A posterior chamber IOL was injected into the capsular bag, unfolding symmetrically with good centration and complete rhexis overlap. OVD was removed from behind and in front of the IOL. Wounds were hydrated with BSS and confirmed self-sealing. The procedure was uncomplicated (CPT 66984)."

**BAD EXAMPLE:**
"Cataract surgery done. IOL placed. No complications."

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (phacoemulsification with IOL implantation)"},
        "indication": {"type": "STRING", "description": "Indication for surgery (visually significant cataract, type/grade)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative including capsulorhexis quality documentation"},

        # Capsulorhexis Quality (primary quality metric — equivalent to CVS)
        "capsulorhexis_quality": {
            "type": "OBJECT",
            "description": "Capsulorhexis quality assessment — primary quality metric",
            "properties": {
                "size_estimate": {"type": "STRING", "description": "Estimated diameter (5-5.5mm ideal)"},
                "centration": {"type": "STRING", "description": "Centered on visual axis, or decentered"},
                "circularity": {"type": "STRING", "description": "Round and smooth, or irregular"},
                "completeness": {"type": "STRING", "description": "Complete CCC, radial tear, or run-out"},
                "continuous_curvilinear": {"type": "BOOLEAN", "description": "True if CCC completed without tears"},
                "overlap_iol_optic": {"type": "BOOLEAN", "description": "True if rhexis edge overlaps IOL optic"},
                "notes": {"type": "STRING"},
            },
        },

        # Cataract Grading
        "cataract_grading": {
            "type": "OBJECT",
            "description": "Cataract classification and nuclear sclerosis grading",
            "properties": {
                "nuclear_sclerosis_grade": {"type": "INTEGER", "description": "1-4 nuclear sclerosis grade"},
                "classification": {"type": "STRING", "description": "Cataract type and density description"},
                "locs_iii_approximate": {"type": "STRING", "description": "Approximate LOCS III grading from surgical video"},
            },
        },

        # IOL Assessment
        "iol_assessment": {
            "type": "OBJECT",
            "description": "Intraocular lens implantation assessment",
            "properties": {
                "implanted": {"type": "BOOLEAN"},
                "position": {"type": "STRING", "description": "in_the_bag, sulcus, anterior_chamber, scleral_fixated"},
                "centration": {"type": "STRING", "description": "well_centered, slightly_decentered, significantly_decentered"},
                "complete_unfolding": {"type": "BOOLEAN"},
                "model": {"type": "STRING", "description": "IOL model if identifiable"},
                "power_diopters": {"type": "STRING", "description": "IOL power if visible"},
                "haptic_orientation": {"type": "STRING", "description": "Haptic orientation if visible"},
                "notes": {"type": "STRING"},
            },
        },

        # Wound Construction
        "wound_construction": {
            "type": "OBJECT",
            "description": "Corneal incision details",
            "properties": {
                "main_incision_location": {"type": "STRING", "description": "temporal, superior, nasal, etc."},
                "main_incision_size_mm": {"type": "STRING", "description": "Estimated incision size in mm"},
                "sideport_location": {"type": "STRING", "description": "Location of paracentesis"},
                "architecture": {"type": "STRING", "description": "clear_corneal, limbal, scleral_tunnel"},
                "closure_method": {"type": "STRING", "description": "stromal_hydration, suture, self_sealing"},
            },
        },

        # Phaco Parameters
        "phaco_parameters": {
            "type": "OBJECT",
            "description": "Machine/OSD parameters from phacoemulsification",
            "properties": {
                "cde": {"type": "STRING", "description": "Cumulative dissipated energy"},
                "ept": {"type": "STRING", "description": "Effective phaco time"},
                "average_power": {"type": "STRING", "description": "Average phaco power %"},
                "vacuum": {"type": "STRING", "description": "Vacuum setting in mmHg"},
                "aspiration_flow": {"type": "STRING", "description": "Aspiration flow rate in cc/min"},
                "ultrasound_mode": {"type": "STRING", "description": "longitudinal, torsional, transversal"},
            },
        },

        # Safety Assessment
        "safety_assessment": {
            "type": "OBJECT",
            "description": "Cataract-specific complication assessment",
            "properties": {
                "posterior_capsule_rupture": {"type": "BOOLEAN"},
                "vitreous_loss": {"type": "BOOLEAN"},
                "zonular_dialysis": {"type": "BOOLEAN"},
                "dropped_nucleus": {"type": "BOOLEAN"},
                "corneal_burn": {"type": "BOOLEAN"},
                "descemet_detachment": {"type": "BOOLEAN"},
                "iris_damage": {"type": "BOOLEAN"},
                "anterior_capsule_tear": {"type": "BOOLEAN"},
                "wound_leak": {"type": "BOOLEAN"},
                "suprachoroidal_hemorrhage": {"type": "BOOLEAN"},
                "overall": {"type": "STRING", "description": "Overall safety summary"},
            },
        },

        # Complexity Classification
        "complexity_classification": {
            "type": "OBJECT",
            "description": "Routine vs complex cataract classification for billing",
            "properties": {
                "classification": {"type": "STRING", "description": "routine or complex"},
                "cpt_code": {"type": "STRING", "description": "66984, 66982, 66987, or 66988"},
                "complexity_factors": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Factors making this complex (dense nucleus, small pupil, etc.)"},
                "justification": {"type": "STRING"},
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
                    "classification": {"type": "STRING"},
                    "nuclear_sclerosis_grade": {"type": "INTEGER"},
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
        "capsulorhexis_quality",
        "cataract_grading",
        "iol_assessment",
        "findings",
        "interventions",
        "safety_assessment",
        "billing_codes",
    ],
}
