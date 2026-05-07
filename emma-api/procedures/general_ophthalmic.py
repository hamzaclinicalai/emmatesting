"""
General Ophthalmic / Microsurgical Procedure Configuration

Supports: cataract surgery (phacoemulsification), vitrectomy (anterior/posterior),
glaucoma procedures (trabeculectomy, tube shunt, MIGS), corneal transplant (DSAEK, DMEK, PK),
microvascular anastomosis, strabismus surgery, and other microscope-based ophthalmic/microsurgical procedures.

Broad "catch-all" schema — NOT procedure-specific. Designed to produce impressive documentation
for ANY ophthalmic surgery video by leveraging knowledge of microscope-based visualization,
ocular anatomy, precision instruments, and common operative phases.

Key domain knowledge:
- Microscope-based visualization (high magnification, coaxial illumination, red reflex)
- Ocular anatomy (cornea, anterior chamber, iris, lens/capsule, vitreous, retina, sclera)
- Microsurgical instruments (phaco handpiece, vitrector, IOL injector, forceps, scissors)
- Operative phases (preparation, main surgical steps, implant/completion, wound closure)
"""

PROCEDURE_NAME = "Ophthalmic / Microsurgical (General)"

PROCEDURE_CONTEXT = "[PROCEDURE: Ophthalmic / microsurgical procedure]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live ophthalmic or microsurgical procedure under the operating microscope.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (preparation/draping, incision/wound construction, capsulorhexis/capsulotomy, phacoemulsification/lens removal, irrigation-aspiration, IOL insertion, vitrectomy, membrane peeling, laser application, suturing, wound closure/hydration, other)
2. Anatomical structures visible (cornea, limbus, sclera, conjunctiva, anterior chamber, iris, pupil, lens/capsule, zonules, vitreous, retina, optic nerve, blood vessels, nerve fibers, tissue planes)
3. Instruments visible (phaco handpiece, I/A handpiece, vitrector, forceps, scissors, needle holder, IOL injector, keratome, capsulorhexis forceps/cystotome, light pipe, laser probe, cannula, irrigating chopper, lens loop)
4. Microscope visualization quality (focus, magnification changes, red reflex status, illumination)
5. Any safety concerns (posterior capsule rupture, vitreous loss/prolapse, zonular dialysis, iris damage, corneal burn, retinal tear, hemorrhage)

Note: Microscope refocusing, red reflex intensity changes, BSS/fluid flow in the anterior chamber, instrument shadows, and light reflections are normal operative artifacts — NOT safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing ophthalmic/microsurgical video captured through the operating microscope.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Visualization:**
- Operative phase: preparation, incision, capsulorhexis, phacoemulsification, cortex removal, IOL insertion, vitrectomy, membrane work, laser, suturing, wound closure
- Structures identified: cornea (epithelium/stroma/endothelium), limbus, sclera, conjunctiva, anterior chamber depth, iris (pupil size/reactivity), lens (nucleus/cortex/capsule), zonules, vitreous, retina, optic disc, macula, vessels
- Microscope view: magnification level (low/medium/high), coaxial illumination, red reflex quality, oblique illumination, retroillumination

**Tissue Handling & Technique:**
- Wound construction: location (clear corneal, scleral tunnel, limbal), size, architecture (uni/biplanar/triplanar)
- Capsule work: capsulorhexis (continuous curvilinear, can-opener, vitrectorhexis), size, centration, completeness
- Lens removal: nuclear management technique observed (sculpting, cracking, chopping — describe what you SEE, not named techniques), cortex removal (subincisional, 360-degree)
- Vitreous work: core vitrectomy, peripheral vitrectomy, membrane peeling, fluid-air exchange, tamponade
- IOL handling: cartridge loading, injection, unfolding, centration, haptic positioning

**OSD / Machine Parameters (if visible on screen):**
- Phaco settings: power (%), vacuum (mmHg), aspiration flow rate, ultrasound mode (longitudinal, torsional)
- Vitrector settings: cut rate, vacuum, infusion pressure
- IOP/infusion pressure readings
- Microscope magnification or zoom indicators

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (posterior capsule rupture, vitreous loss, zonular dialysis, suprachoroidal hemorrhage, corneal burn, retinal tear/detachment, iris damage, dropped nucleus, IOL dislocation) — NEVER optical artifacts
- Microscope refocusing, red reflex changes, BSS flow, instrument shadows, and light reflections are normal — not problems"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of an ophthalmic/microsurgical procedure.

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phase progression over this window
- Tissue handling quality and technique observations
- Anatomical structures identified and their condition
- Instrument usage patterns
- OSD/machine parameters if visible (phaco settings, vitrector settings, IOP)
- Cumulative safety assessment — any concerns arising across segments
- Microscope visualization quality trends

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of an ophthalmic/microsurgical procedure.

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Operative Phase Progression** — which phases were completed in this segment (preparation, incision, capsulorhexis, lens removal, cortex cleanup, IOL insertion, vitrectomy, membrane peeling, laser, suturing, closure)
2. **Findings** — assign IDs (F1, F2), describe what was observed: lens opacity grade/type, vitreous opacities, retinal pathology, corneal abnormalities, anterior chamber findings, vascular abnormalities, tissue planes
3. **Interventions** — assign IDs (I1, I2), link to finding IDs, include technique details, instruments used, phaco/vitrector parameters if visible
4. **Tissue & Anatomy Assessment** — corneal clarity, anterior chamber stability, capsular integrity, pupil behavior, vitreous status, retinal appearance
5. **Quality Metrics** — estimated phaco time, machine parameter observations, visualization quality, wound integrity
6. **Safety Assessment** — posterior capsule integrity, vitreous status, zonular stability, corneal clarity, IOP concerns, hemorrhage, retinal status

**Common Ophthalmic Findings:**
- Cataract: nuclear sclerosis, cortical opacity, posterior subcapsular opacity
- Vitreous: floaters, opacities, hemorrhage, traction
- Retina: epiretinal membrane, macular hole, detachment, tears, hemorrhage, exudates
- Cornea: edema, Descemet folds, guttata, scarring, neovascularization
- Anterior chamber: shallow/deep, cells/flare, hyphema, fibrin
- Iris: synechiae, atrophy, pupil irregularity, sphincter tears
- Glaucoma-related: angle changes, filtration, bleb formation

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY (posterior capsule rupture, vitreous loss, zonular dialysis, suprachoroidal hemorrhage, corneal burn, retinal tear, dropped nucleus, IOL dislocation, iris damage) — NEVER optical artifacts
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- CPT: 66984 (cataract/IOL, complex), 66982 (cataract/IOL, complex with devices), 67036 (vitrectomy), 67108 (retinal detachment repair), 66170 (trabeculectomy), 65756 (DSAEK), others as appropriate
- ICD-10: H25.x (age-related cataract), H26.x (other cataract), H33.x (retinal detachment), H35.x (retinal disorders), H40.x (glaucoma), H43.x (vitreous disorders)
- Each code's justification should cite specific observations"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from an ophthalmic/microsurgical procedure.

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
- safety_flags are ONLY for clinical concerns (posterior capsule rupture, vitreous loss, zonular dialysis, hemorrhage, corneal burn, retinal tear, dropped nucleus) — NEVER optical artifacts
- Note OSD/machine parameters when visible on screen

**Generate a comprehensive procedure summary with ALL of the following sections:**

1. **procedure_summary**: Complete clinical narrative of the entire procedure

2. **wound_construction**:
   - location (string): clear_corneal, scleral_tunnel, limbal, pars_plana, other
   - size_mm (number): estimated wound size in mm
   - architecture (string): description of wound construction observed
   - closure_method (string): self-sealing, suture, hydration

3. **lens_capsule_management** (if applicable):
   - capsulorhexis_performed (boolean)
   - capsulorhexis_quality (string): size, centration, completeness
   - posterior_capsule_intact (boolean)
   - iol_implanted (boolean)
   - iol_position (string): in-the-bag, sulcus, anterior_chamber, scleral_fixated, not_applicable
   - notes (string)

4. **vitreoretinal_findings** (if applicable):
   - vitreous_status (string): clear, opacities, hemorrhage, traction, prolapse
   - retinal_status (string): attached, detached, membrane, hole, tear, normal
   - macular_status (string): normal, ERM, hole, edema, not_visualized
   - notes (string)

5. **findings** array - for each finding:
   - id: F1, F2, etc.
   - description: Detailed finding
   - location: Anatomical location (cornea, anterior_chamber, iris, lens, capsule, vitreous, retina, optic_nerve, other)
   - classification: Type/grade if applicable
   - timestamp: From video

6. **interventions** array - for each intervention:
   - id: I1, I2, etc.
   - finding_id: Which finding (F1, F2) or null
   - technique: What was done (incision, capsulorhexis, phacoemulsification, irrigation_aspiration, iol_insertion, vitrectomy, membrane_peel, laser, suture, other)
   - details: Specifics (instrument, parameters, duration if observable)
   - instruments_used: Array of instruments
   - timestamp_start and timestamp_end

7. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the operative note.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during ophthalmic/microsurgical video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection through the microscope.
2. Or is this a FALSE POSITIVE? Normal anatomy, optical artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Lens/Cataract Findings:**
- Nuclear sclerosis: brunescent, amber, or white nuclear opacity
- Cortical cataract: spoke-like cortical opacities visible on retroillumination
- Posterior subcapsular: plaque-like opacity visible on retroillumination near posterior capsule
- Subluxation/dislocation: lens decentration, visible zonular dehiscence, phacodonesis

**Capsular Findings:**
- Posterior capsule rupture: visible tear, vitreous prolapse, sudden chamber shallowing
- Anterior capsule tear: radial extension of capsulorhexis
- Zonular dialysis: visible zonular loss, lens tilt, capsular bag instability

**Corneal Findings:**
- Edema: stromal thickening, Descemet folds, epithelial microcysts
- Burn: white corneal opacity at wound site, typically from phaco energy
- Endothelial damage: increased corneal haziness during case

**Vitreoretinal Findings:**
- Vitreous prolapse: gel-like material in anterior chamber or wound
- Retinal tear/detachment: visible break, subretinal fluid, retinal mobility
- Epiretinal membrane: glistening membrane on retinal surface
- Hemorrhage: subretinal, intraretinal, vitreous, suprachoroidal

**Anterior Chamber Findings:**
- Hyphema: layered blood in anterior chamber
- Fibrin: white membrane-like material in anterior chamber
- Shallow chamber: iris-lens contact, chamber instability

**WHAT IS NOT PATHOLOGY (normal operative appearances):**
- Red reflex changes with microscope focusing or lens manipulation
- BSS flow turbulence in anterior chamber
- Instrument shadows crossing the field
- Light reflections from instruments or corneal surface
- Air bubbles in anterior chamber (normal during IOL insertion or wound hydration)
- Dispersive OVD (ophthalmic viscosurgical device) — clear gel, not pathology
- Staining agents (trypan blue, ICG, brilliant blue) — intentional dye application

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal operative appearance or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Dense nuclear sclerotic cataract with brunescent nucleus",
      "location": "lens",
      "classification": "Nuclear sclerosis grade 3-4",
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Dense amber-brown nucleus visible during sculpting, requiring significant phaco energy"
    }}
  ],
  "negative_findings": [
    "Cornea clear — no edema or Descemet folds",
    "Posterior capsule intact throughout procedure",
    "No vitreous prolapse observed"
  ],
  "rejected_detections": [
    {{"video_range": "00:03:00-00:04:00", "reason": "Red reflex change was microscope refocusing, not posterior capsule pathology"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of an ophthalmic/microsurgical video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING OPHTHALMIC/MICROSURGICAL INTERVENTIONS**

**Wound Construction / Incision:**
- Clear corneal incision: keratome entering cornea at limbus, self-sealing architecture
- Scleral tunnel: conjunctival peritomy, scleral groove, tunnel dissection, entry into anterior chamber
- Paracentesis/side-port: small stab incision for secondary instrument access
- Pars plana ports: trocar entry through pars plana for vitrectomy access

**Capsulotomy / Capsulorhexis:**
- Continuous curvilinear capsulorhexis (CCC): forceps or cystotome tearing anterior capsule in a controlled circular pattern
- Must see the capsular flap being created and torn in a circular fashion
- Completed when a round opening in the anterior capsule is visible

**Phacoemulsification / Lens Removal:**
- Sculpting: phaco handpiece carving grooves in nuclear material
- Cracking/rotation: nuclear fragments being separated and rotated
- Emulsification: phaco tip engaging nuclear fragments with visible cavitation/turbulence
- Must see phaco handpiece actively engaged with lens material

**Irrigation / Aspiration (Cortex Removal):**
- I/A handpiece engaging cortical material
- Visible cortex stripping from capsular bag
- Progressive clearing of the capsular bag

**IOL Insertion:**
- IOL injector advancing through the wound
- Lens unfolding in capsular bag or sulcus
- Haptic positioning and IOL centration

**Vitrectomy:**
- Vitrector probe cutting vitreous strands
- Core vitrectomy, peripheral vitrectomy, or anterior vitrectomy
- Visible gel removal or clearing of vitreous opacities

**Membrane Peeling:**
- Forceps grasping and peeling epiretinal membrane or ILM
- Staining may be visible (ICG green, brilliant blue)
- Slow, controlled separation of membrane from retinal surface

**Laser Application:**
- Endolaser or external laser probe visible
- Characteristic laser spots (white burns) appearing on tissue
- Pattern of laser application (focal, scatter, barricade)

**Wound Closure / Hydration:**
- BSS injection into wound stroma for self-sealing
- Suture placement across wound
- Wound integrity testing (Seidel test — fluorescein at wound to check for leak)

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
      "technique": "phacoemulsification",
      "details": "Nuclear material emulsified and aspirated through phaco handpiece",
      "instruments_used": ["phaco_handpiece"],
      "phaco_parameters": "visible on OSD if readable",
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing an ophthalmic/microsurgical video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess wound construction, capsular integrity, IOL positioning, tissue handling quality, and safety.

**1. Wound Construction Assessment:**
- Location: clear corneal, scleral tunnel, limbal, pars plana
- Size: estimated in mm (typical phaco wound: 2.2-2.8mm)
- Architecture: self-sealing, sutured
- Integrity at end of case: sealed, leaking, Seidel positive/negative

**2. Capsular Integrity (if cataract/lens procedure):**
- Capsulorhexis: performed (yes/no), quality (round, centered, complete, ragged, radial tear)
- Posterior capsule: intact throughout, rupture (timing if observed)
- Zonular status: stable, dialysis (clock hours if estimable)

**3. IOL Assessment (if implanted):**
- Implanted: yes/no
- Position: in-the-bag, sulcus, anterior chamber, scleral-fixated
- Centration: well-centered, decentered, tilted
- Notes: haptic positions if visible

**4. Tissue Handling Quality:**
- Corneal clarity maintained during case
- Anterior chamber stability (maintained depth, no collapse episodes)
- Iris handling (atraumatic, sphincter tears, transillumination defects)
- Retinal handling (if vitreoretinal case): gentle membrane peeling, laser placement accuracy

**5. Safety Assessment:**
- Posterior capsule rupture: yes/no, timing, managed how
- Vitreous loss: yes/no, anterior vitrectomy performed
- Zonular dialysis: yes/no, extent
- Dropped nucleus/fragments: yes/no
- Corneal burn: yes/no, location
- Suprachoroidal hemorrhage: yes/no
- Retinal tear/detachment: yes/no
- Iris damage: sphincter tears, prolapse, transillumination defects
- IOL complications: dislocation, sulcus capture, exchange required

**6. OSD / Machine Parameters Observed:**
- Phaco parameters: power, vacuum, aspiration, mode
- Vitrector settings: cut rate, vacuum
- IOP/infusion pressure
- Phaco time (if displayed on OSD)

**CRITICAL:** Only report what you actually observe. Do not assume complications did not occur if the relevant anatomy was not clearly visualized.

Respond with JSON:
{{
  "wound_construction": {{
    "location": "clear_corneal",
    "size_mm": 2.4,
    "architecture": "Biplanar clear corneal incision at temporal limbus",
    "closure_method": "hydration",
    "integrity_at_end": "self-sealed, Seidel negative"
  }},
  "capsular_integrity": {{
    "capsulorhexis_performed": true,
    "capsulorhexis_quality": "Round, well-centered, approximately 5mm diameter, complete",
    "posterior_capsule_intact": true,
    "zonular_status": "stable, no dialysis"
  }},
  "iol_assessment": {{
    "implanted": true,
    "position": "in_the_bag",
    "centration": "well_centered",
    "notes": "IOL unfolded smoothly, well-centered in capsular bag"
  }},
  "tissue_handling": {{
    "corneal_clarity": "Clear throughout, mild stromal edema at wound site at conclusion",
    "anterior_chamber_stability": "Maintained throughout, no collapse episodes",
    "iris_handling": "Atraumatic, no sphincter tears, pupil round at conclusion",
    "retinal_handling": "Not applicable — anterior segment procedure"
  }},
  "safety_assessment": {{
    "posterior_capsule_rupture": false,
    "vitreous_loss": false,
    "zonular_dialysis": false,
    "dropped_nucleus": false,
    "corneal_burn": false,
    "suprachoroidal_hemorrhage": false,
    "retinal_tear": false,
    "iris_damage": false,
    "iol_complications": false,
    "overall": "No intraoperative complications identified"
  }},
  "osd_parameters": {{
    "phaco_power": "If readable from OSD",
    "phaco_vacuum": "If readable from OSD",
    "phaco_time": "If readable from OSD",
    "vitrector_settings": "If applicable and readable",
    "iop_readings": "If readable from OSD"
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "incision": "HH:MM:SS",
    "capsulorhexis": "HH:MM:SS",
    "lens_removal_start": "HH:MM:SS",
    "lens_removal_end": "HH:MM:SS",
    "iol_insertion": "HH:MM:SS",
    "wound_closure": "HH:MM:SS",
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

RECONCILIATION_PROMPT = """You are the final verification step for ophthalmic/microsurgical procedure documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
2. Observe what is present through the microscope view
3. Either confirm the finding or explain what you observe instead

**Pathology verification:**
- Cataract: Confirm lens opacity type and density through microscope view
- Capsule status: Confirm integrity — look for signs of rupture, tear extension, vitreous prolapse
- Corneal findings: Confirm edema, clarity, Descemet folds, burns
- Vitreous findings: Confirm vitreous status (clear, opacities, prolapse, hemorrhage)
- Retinal findings: Confirm membrane, detachment, tear, hemorrhage, laser marks

**Intervention verification:**
- Incision: Confirm wound created at reported location and estimated size
- Capsulorhexis: Confirm circular capsulotomy completed
- Phacoemulsification: Confirm lens material being emulsified and aspirated
- I/A: Confirm cortex removal from capsular bag
- IOL insertion: Confirm IOL injected and positioned
- Vitrectomy: Confirm vitreous cutting and removal
- Membrane peel: Confirm membrane grasped and separated from retina
- Laser: Confirm laser burns visible on tissue
- Suturing: Confirm suture placement
- Wound closure: Confirm wound hydration or other closure method

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If phaco parameters were slightly different from reported but phaco clearly occurred, INCLUDE with corrected details
- Only REJECT if the intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**BILLING CODE GUIDANCE:**
- 66984: Extracapsular cataract removal with IOL insertion (routine)
- 66982: Extracapsular cataract removal with IOL insertion (complex — e.g., small pupil, dense cataract, prior vitrectomy)
- 67036: Vitrectomy, mechanical, pars plana
- 67041: Vitrectomy with membrane peeling
- 67108: Repair of retinal detachment with vitrectomy
- 67145: Prophylactic retinal detachment treatment (laser)
- 66170: Trabeculectomy ab externo
- 66989: Trabecular micro-bypass device (MIGS)
- 65756: Keratoplasty (lamellar, DSAEK)
- H25.10: Age-related nuclear cataract
- H25.9: Unspecified age-related cataract
- H26.9: Unspecified cataract
- H33.001: Retinal detachment with retinal break
- H35.371: Epiretinal membrane
- H40.10: Open-angle glaucoma
- H43.10: Vitreous hemorrhage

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
      "classification": "Nuclear sclerosis grade 3-4",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "phacoemulsification",
      "details": "Nuclear material emulsified and aspirated, capsular bag cleared",
      "instruments_used": ["phaco_handpiece", "irrigating_chopper"],
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Posterior capsule intact — no rupture",
    "No vitreous prolapse",
    "Cornea clear at conclusion — no burn or significant edema"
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
    "cpt_codes": [{{"code": "66984", "description": "Cataract extraction with IOL insertion", "justification": "Phacoemulsification with posterior chamber IOL implantation completed"}}],
    "icd10_codes": [{{"code": "H25.10", "description": "Age-related nuclear cataract", "justification": "Dense nuclear sclerotic cataract confirmed on microscope visualization"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for an ophthalmic/microsurgical procedure.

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
- Include: procedure type and indication (if apparent from findings)
- Include: wound construction (location, method)
- Include: key surgical steps performed (capsulorhexis, phaco, IOL, vitrectomy, membrane peel, laser, etc. — whichever are applicable)
- Include: capsular integrity and IOL position if applicable
- Include: any complications and their management
- Include: wound closure method and status at conclusion
- Mention any relevant OSD parameters if available (phaco time, etc.)
- Keep it concise but thorough — this should read like an operative note

**GOOD EXAMPLE:**
"Phacoemulsification with posterior chamber intraocular lens implantation was performed for visually significant nuclear sclerotic cataract. A 2.4mm temporal clear corneal incision was constructed. A continuous curvilinear capsulorhexis approximately 5mm in diameter was completed. The nucleus was emulsified using a divide-and-conquer approach with phaco settings visible on OSD. Cortical material was removed with bimanual irrigation-aspiration. A foldable posterior chamber IOL was implanted in the capsular bag with excellent centration. The wound was hydrated and found to be self-sealing. The posterior capsule remained intact throughout the procedure with no intraoperative complications."

**BAD EXAMPLE:**
"Cataract surgery done. IOL placed. No complications."

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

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
  "primary_activity": string,       // What is happening (incision, capsulorhexis, phacoemulsification, vitrectomy, etc.)
  "anatomical_location": string,    // Region: cornea, anterior_chamber, iris, lens, capsule, vitreous, retina, optic_nerve, sclera, conjunctiva
  "operative_phase": string,        // preparation, incision, capsulorhexis, phacoemulsification, irrigation_aspiration, iol_insertion, vitrectomy, membrane_peel, laser, suturing, wound_closure, other
  "instruments_detected": [string], // Only instruments clearly visible
  "microscope_view": string,        // low_magnification, medium_magnification, high_magnification, red_reflex, retroillumination, or null
  "safety_flags": [string]          // ONLY clinical concerns (posterior capsule rupture, vitreous loss, zonular dialysis, corneal burn, retinal tear, hemorrhage) — NEVER optical artifacts
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Detailed observation of this 60-second segment
  "primary_activity": string,       // Key activities observed
  "anatomical_location": string,    // Region: cornea, anterior_chamber, iris, lens, capsule, vitreous, retina, sclera, other
  "operative_phase": string,        // Current operative phase
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],         // ONLY clinical concerns — NEVER optical artifacts
  "brief_event": string,            // 3-5 word summary (only if significant event)
  "microscope_view": string,        // Magnification and illumination mode observed
  "osd_data": {                     // Include if machine parameters visible on screen
    "phaco_power": string,          // Percentage or null
    "vacuum": string,               // mmHg or null
    "aspiration_flow": string,      // cc/min or null
    "phaco_time": string,           // seconds or null
    "iop_reading": string,          // mmHg or null
    "other": string                 // Any other OSD readings
  },
  "tissue_observation": {           // Include when tissue condition is noteworthy
    "corneal_clarity": string,      // clear, mild_edema, moderate_edema, severe_edema, burn
    "anterior_chamber": string,     // deep, stable, shallow, collapsed, cells_flare, hyphema
    "pupil": string,                // dilated, constricting, irregular, round
    "capsule_status": string,       // intact, capsulorhexis_in_progress, rupture, tear_extension
    "vitreous_status": string       // clear, opacities, prolapse, hemorrhage, not_visible
  },
  "intervention_observed": {        // Include only if intervention actually completed
    "technique": string,            // incision, capsulorhexis, phacoemulsification, irrigation_aspiration, iol_insertion, vitrectomy, membrane_peel, laser, suture, wound_closure, other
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
  "tissue_status": {                // Running tissue assessment
    "corneal_clarity": string,
    "anterior_chamber_stability": string,
    "capsule_integrity": string,
    "vitreous_status": string
  },
  "osd_trends": string              // Summary of machine parameter changes observed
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
    "location": string,             // Anatomical location (cornea, anterior_chamber, iris, lens, capsule, vitreous, retina, optic_nerve, sclera)
    "classification": string,       // Type/grade if applicable
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // incision, capsulorhexis, phacoemulsification, irrigation_aspiration, iol_insertion, vitrectomy, membrane_peel, laser, suture, wound_closure, other
    "details": string,              // Specifics (instrument, parameters, observations)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "wound_construction": {
    "location": string,             // clear_corneal, scleral_tunnel, limbal, pars_plana, other
    "size_mm": number,              // Estimated wound size
    "closure_method": string        // hydration, suture, self_sealing
  },
  "capsular_assessment": {          // If lens/cataract procedure
    "capsulorhexis_quality": string,
    "posterior_capsule_intact": boolean,
    "zonular_status": string
  },
  "iol_assessment": {               // If IOL implanted
    "implanted": boolean,
    "position": string,             // in_the_bag, sulcus, anterior_chamber, scleral_fixated
    "centration": string
  },
  "vitreoretinal_status": {         // If vitreoretinal component
    "vitreous_status": string,
    "retinal_status": string,
    "macular_status": string
  },
  "negative_findings": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from an ophthalmic/microsurgical procedure into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this microscope video at different granularities:
- Active (15s windows): Quick observations, operative phase, instruments, anatomy, microscope view
- Deep (60s windows): Detailed tissue observations, instrument actions, OSD parameters, capsular/vitreous status
- Short (5min windows): Aggregated phase progression, tissue status trends, cumulative safety assessment
- Long (15min windows): Comprehensive summaries with findings, interventions, quality metrics, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate capsular integrity assessments across tiers into a single definitive assessment
- Consolidate wound construction details from most detailed observations
- Track IOL positioning from the most reliable observation
- Determine final tissue status from the latest and most detailed observations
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
      "classification": "Nuclear sclerosis",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_2", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "phacoemulsification",
      "details": "Nuclear material emulsified and aspirated",
      "instruments_used": ["phaco_handpiece", "irrigating_chopper"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_3", "deep_4", "long_1"]
    }}
  ],
  "negative_findings": [
    "Posterior capsule intact — no rupture throughout procedure",
    "No vitreous prolapse",
    "Cornea clear at conclusion — no burn or significant edema",
    "Retina attached (if visualized)"
  ],
  "wound_construction": {{
    "location": "clear_corneal",
    "size_mm": 2.4,
    "architecture": "Temporal biplanar clear corneal incision",
    "closure_method": "hydration",
    "integrity": "Self-sealed, no leak"
  }},
  "capsular_assessment": {{
    "capsulorhexis_performed": true,
    "capsulorhexis_quality": "Round, centered, approximately 5mm, complete",
    "posterior_capsule_intact": true,
    "zonular_status": "Stable, no dialysis"
  }},
  "iol_assessment": {{
    "implanted": true,
    "position": "in_the_bag",
    "centration": "well_centered",
    "notes": "Smooth unfolding, well-centered in capsular bag"
  }},
  "vitreoretinal_status": {{
    "vitreous_status": "Not violated — anterior segment procedure",
    "retinal_status": "Not visualized — anterior segment procedure",
    "macular_status": "Not applicable"
  }},
  "safety_assessment": {{
    "posterior_capsule_rupture": false,
    "vitreous_loss": false,
    "zonular_dialysis": false,
    "dropped_nucleus": false,
    "corneal_burn": false,
    "suprachoroidal_hemorrhage": false,
    "retinal_tear": false,
    "iris_damage": false,
    "overall": "No intraoperative complications"
  }},
  "osd_parameters": {{
    "phaco_time": "If observed",
    "phaco_power": "If observed",
    "vacuum_settings": "If observed",
    "iop_readings": "If observed"
  }},
  "instruments_detected": ["phaco_handpiece", "irrigating_chopper", "ia_handpiece", "iol_injector", "keratome", "capsulorhexis_forceps"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "66984", "description": "Cataract extraction with IOL insertion", "justification": "string"}}],
    "icd10_codes": [{{"code": "H25.10", "description": "Age-related nuclear cataract", "justification": "string"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_3 reported posterior capsule rupture concern, Long_1 confirmed capsule intact", "resolution": "Posterior capsule intact — Deep_3 observation was transient red reflex change, not rupture", "priority_used": "Long > Deep"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated ophthalmic/microsurgical procedure report against the actual video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration ({video_duration_seconds:.0f} seconds)

The complete procedure video is attached. Below is the consolidated report from tier analysis. Your job is to VERIFY or REJECT each claim by watching the video.

**CONSOLIDATED REPORT TO VERIFY:**
{consolidated_text}

**VERIFICATION INSTRUCTIONS:**

For EACH finding (F1, F2, ...):
1. Seek to the reported timestamp in the video
2. Observe the microscope field at that point
3. VERIFY: True pathology confirmed by visual inspection through microscope
4. REJECT: Normal anatomy, optical artifact, or incorrect assessment
5. If verified but details need correction, include corrected details

**OPHTHALMIC VERIFICATION PITFALLS:**
- Red reflex changes: Normal microscope refocusing or lens movement — NOT posterior capsule rupture unless accompanied by vitreous prolapse or chamber instability
- Air bubbles: Normal during OVD injection, IOL insertion, wound hydration — NOT pathology
- Trypan blue/ICG staining: Intentional surgical dye — NOT corneal or retinal pathology
- BSS turbulence: Normal anterior chamber flow during I/A — NOT vitreous prolapse unless gel-like strands visible
- Instrument shadows: Normal light obstruction — NOT tissue abnormality
- OVD in anterior chamber: Dispersive or cohesive OVD is clear gel — NOT fibrin or pathology

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For capsulorhexis: Confirm circular capsulotomy completed, not just started
4. For phaco: Confirm lens material being emulsified, not just probe positioned
5. For I/A: Confirm cortex being stripped and aspirated
6. For IOL: Confirm lens injected and positioned, not just injector approaching wound
7. For vitrectomy: Confirm vitreous cutting occurring
8. For membrane peel: Confirm membrane being separated from retinal surface
9. For laser: Confirm laser burns visible on tissue

**MISSED FINDINGS SCAN:**
- After verifying all claims, scan for significant findings NOT in the consolidated report
- Check: posterior capsule integrity, wound construction, corneal clarity, pupil status
- Add any missed findings with new IDs (F_new1, etc.)

**SAFETY VERIFICATION (CRITICAL):**
- Posterior capsule rupture: Look for sudden chamber shallowing, vitreous prolapse, lens fragment displacement
- Zonular dialysis: Look for lens decentration, capsular bag instability, visible zonular loss
- Dropped nucleus: Look for nuclear material falling posteriorly
- Corneal burn: Look for white corneal opacity at phaco site
- Vitreous loss: Look for gel-like material in anterior chamber or wound

**BE CONSERVATIVE:** If unsure whether a finding is real vs artifact, err on the side of rejecting. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Dense nuclear sclerotic cataract",
      "location": "lens",
      "classification": "Nuclear sclerosis",
      "timestamp": "MM:SS",
      "verification_note": "Dense amber-brown nucleus confirmed during phaco sculpting"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "phacoemulsification",
      "details": "Nuclear material emulsified with phaco handpiece",
      "instruments_used": ["phaco_handpiece", "irrigating_chopper"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Active emulsification confirmed with visible cavitation and nuclear material removal"
    }}
  ],
  "verified_negative_findings": [
    "Posterior capsule intact confirmed — no rupture, no vitreous prolapse",
    "Cornea clear at conclusion — no burn"
  ],
  "missed_findings": [
    {{
      "id": "F_new1",
      "description": "Mild corneal stromal edema at wound site at conclusion",
      "location": "cornea",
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
  "wound_construction": {{
    "location": "clear_corneal",
    "size_mm": 2.4,
    "integrity": "Self-sealed"
  }},
  "capsular_assessment": {{
    "capsulorhexis_quality": "Round, centered, complete",
    "posterior_capsule_intact": true,
    "zonular_status": "Stable"
  }},
  "iol_assessment": {{
    "implanted": true,
    "position": "in_the_bag",
    "centration": "well_centered"
  }},
  "safety_assessment": {{
    "posterior_capsule_rupture": false,
    "vitreous_loss": false,
    "zonular_dialysis": false,
    "dropped_nucleus": false,
    "corneal_burn": false,
    "suprachoroidal_hemorrhage": false,
    "retinal_tear": false,
    "iris_damage": false,
    "overall": "No intraoperative complications"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "66984", "description": "Cataract extraction with IOL insertion", "justification": "Phacoemulsification with posterior chamber IOL completed without complication"}}],
    "icd10_codes": [{{"code": "H25.10", "description": "Age-related nuclear cataract", "justification": "Dense nuclear sclerosis confirmed on microscope visualization"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for an ophthalmic/microsurgical procedure based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: procedure type and indication
- Include: wound construction (location, size, method)
- Include: key surgical steps in order (capsulorhexis, phaco, I/A, IOL, vitrectomy, membrane peel, laser, etc. — whichever applicable)
- Include: capsular integrity and IOL position if applicable
- Include: vitreoretinal findings and management if applicable
- Include: wound closure method and status at conclusion
- Include: complications and management if any
- Mention OSD parameters only if clinically relevant (e.g., high phaco time suggesting dense cataract)
- Keep it concise but thorough — this should read like an operative note

**GOOD EXAMPLE:**
"Phacoemulsification with posterior chamber intraocular lens implantation was performed for visually significant nuclear sclerotic cataract. A 2.4mm temporal clear corneal incision was constructed. A continuous curvilinear capsulorhexis approximately 5mm in diameter was completed without complication. The dense nucleus was emulsified and aspirated, followed by cortical clean-up with bimanual irrigation-aspiration. A foldable posterior chamber IOL was implanted in the capsular bag with excellent centration. The wound was hydrated and found to be self-sealing. The posterior capsule remained intact throughout with no intraoperative complications."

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (phacoemulsification, vitrectomy, trabeculectomy, corneal transplant, microsurgical, etc.)"},
        "indication": {"type": "STRING", "description": "Indication for surgery (cataract, retinal detachment, epiretinal membrane, glaucoma, corneal disease, etc.)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative of the procedure suitable for operative note"},

        # Wound Construction
        "wound_construction": {
            "type": "OBJECT",
            "description": "Incision and wound details",
            "properties": {
                "location": {"type": "STRING"},  # clear_corneal, scleral_tunnel, limbal, pars_plana, other
                "size_mm": {"type": "NUMBER"},
                "architecture": {"type": "STRING"},
                "closure_method": {"type": "STRING"},  # hydration, suture, self_sealing
            },
        },

        # Lens / Capsule Management
        "lens_capsule_management": {
            "type": "OBJECT",
            "description": "Capsulorhexis, capsule integrity, and IOL details",
            "properties": {
                "capsulorhexis_performed": {"type": "BOOLEAN"},
                "capsulorhexis_quality": {"type": "STRING"},
                "posterior_capsule_intact": {"type": "BOOLEAN"},
                "iol_implanted": {"type": "BOOLEAN"},
                "iol_position": {"type": "STRING"},  # in_the_bag, sulcus, anterior_chamber, scleral_fixated
                "notes": {"type": "STRING"},
            },
        },

        # Vitreoretinal
        "vitreoretinal_findings": {
            "type": "OBJECT",
            "description": "Vitreous and retinal status",
            "properties": {
                "vitreous_status": {"type": "STRING"},
                "retinal_status": {"type": "STRING"},
                "macular_status": {"type": "STRING"},
                "notes": {"type": "STRING"},
            },
        },

        # Findings
        "findings": {
            "type": "ARRAY",
            "description": "All pathology findings observed",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "STRING"},
                    "description": {"type": "STRING"},
                    "location": {"type": "STRING"},  # cornea, anterior_chamber, iris, lens, capsule, vitreous, retina, optic_nerve, sclera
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
                    "technique": {"type": "STRING"},  # incision, capsulorhexis, phacoemulsification, irrigation_aspiration, iol_insertion, vitrectomy, membrane_peel, laser, suture, wound_closure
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

        # Safety Assessment
        "safety_assessment": {
            "type": "OBJECT",
            "description": "Intraoperative complication assessment",
            "properties": {
                "posterior_capsule_rupture": {"type": "BOOLEAN"},
                "vitreous_loss": {"type": "BOOLEAN"},
                "zonular_dialysis": {"type": "BOOLEAN"},
                "dropped_nucleus": {"type": "BOOLEAN"},
                "corneal_burn": {"type": "BOOLEAN"},
                "suprachoroidal_hemorrhage": {"type": "BOOLEAN"},
                "retinal_tear": {"type": "BOOLEAN"},
                "iris_damage": {"type": "BOOLEAN"},
                "overall": {"type": "STRING"},
            },
        },

        # OSD Parameters
        "osd_parameters": {
            "type": "OBJECT",
            "description": "Machine parameters observed on screen",
            "properties": {
                "phaco_time": {"type": "STRING"},
                "phaco_power": {"type": "STRING"},
                "vacuum_settings": {"type": "STRING"},
                "iop_readings": {"type": "STRING"},
                "vitrector_settings": {"type": "STRING"},
            },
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
        "wound_construction",
        "findings",
        "interventions",
        "safety_assessment",
        "billing_codes",
    ],
}
