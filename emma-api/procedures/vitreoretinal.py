"""
Vitreoretinal Surgery (Pars Plana Vitrectomy) Procedure Configuration

Supports: PPV for vitreous floaters/opacities, ERM (epiretinal membrane) peel,
macular hole repair, retinal detachment repair (rhegmatogenous, tractional),
vitreous hemorrhage clearance, dropped nucleus/IOL, and combined phaco-vitrectomy.

Key quality metrics:
- Vitreous clearance assessment — core, PVD, peripheral, vitreous base, residual traction
- Membrane peel quality (when applicable) — type, staining, completeness, iatrogenic breaks
- Retinal status at conclusion — breaks treated, retina attached, tamponade appropriate
"""

PROCEDURE_NAME = "Pars Plana Vitrectomy (Vitreoretinal Surgery)"

PROCEDURE_CONTEXT = "[PROCEDURE: Vitreoretinal surgery — pars plana vitrectomy (PPV)]"

# ============================================================================
# Tier Prompts
# ============================================================================

ACTIVE_THINKING_PROMPT = f"""You are an AI clinical documentation assistant observing a live vitreoretinal surgery (pars plana vitrectomy) through the operating microscope with wide-angle viewing.

{PROCEDURE_CONTEXT}

Analyze the last ~15 seconds of video. Document:
1. Current operative phase (preparation, conjunctival_scleral_prep, trocar_placement, infusion_confirmation, core_vitrectomy, pvd_induction, peripheral_vitrectomy, chromovitrectomy, membrane_peeling, retinal_inspection, endolaser_cryotherapy, fluid_air_exchange, tamponade, trocar_removal, subconjunctival_injection)
2. Anatomical structures visible (vitreous cavity, retina, macula, fovea, optic disc, posterior hyaloid, epiretinal membrane, ILM, sclera, conjunctiva, choroid, retinal vessels, peripheral retina, vitreous base, ora serrata)
3. Instruments visible (vitrector, light pipe, chandelier light, endolaser probe, membrane forceps, backflush cannula, FAX cannula, scleral depressor, trocar/valved cannula, diamond-dusted scraper, PFCL cannula, silicone oil cannula, infusion line)
4. Visualization system (wide-angle viewing / RESIGHT / BIOM / contact lens / standard microscope / chandelier illumination)
5. Any safety concerns (iatrogenic retinal break, retinal detachment, lens touch, infusion malposition, intraoperative hemorrhage, subretinal PFCL, hypotony)

Note: Wide-angle viewing peripheral distortion, contact lens condensation, light pipe reflections, staining dye (BBG/ICG/trypan blue), PFCL bubbles, air-fluid interface during FAX, vitrector cavitation/turbulence, endolaser aiming beam, trocar shadows, and microscope refocusing are normal operative appearances — NOT safety concerns.
Note: List instruments you see, but do not infer that an intervention completed just because an instrument is visible.

Write exactly two concise sentences (20-25 words total). Only document what you directly observe."""

DEEP_THOUGHT_PROMPT = f"""You are an AI clinical documentation assistant analyzing vitreoretinal surgery (pars plana vitrectomy) video captured through the operating microscope.

{PROCEDURE_CONTEXT}

Analyze the last ~60 seconds. Document only what you directly observe:

**Anatomy & Visualization:**
- Operative phase: preparation, conjunctival_scleral_prep, trocar_placement, infusion_confirmation, core_vitrectomy, pvd_induction, peripheral_vitrectomy, chromovitrectomy, membrane_peeling, retinal_inspection, endolaser_cryotherapy, fluid_air_exchange, tamponade, trocar_removal, subconjunctival_injection
- Structures identified: vitreous (clarity, density, hemorrhage), retina (color, vasculature, pathology), macula (foveal reflex, membrane, hole), optic disc, posterior hyaloid (attached/detached), peripheral retina, vitreous base, ora serrata
- Visualization system: wide-angle viewing (RESIGHT/BIOM/contact lens), standard microscope, illumination (light pipe, chandelier, twin light)

**Vitreous Clearance Assessment (when relevant):**
If vitrectomy is being performed:
1. Core vitrectomy progress (central vitreous clearing)
2. Posterior hyaloid status (attached, partially separated, fully separated — look for Weiss ring as sign of PVD)
3. Peripheral vitreous removal (with or without scleral depression)
4. Vitreous base status (trimmed, residual vitreous at ora serrata)
5. Residual traction on retina

**Membrane Peel Observation (when applicable):**
If membrane work is being performed, describe what you SEE:
- Membrane lifting/separation from retinal surface
- Color change from staining (BBG = blue, ICG = green, trypan blue = blue-purple)
- Forceps engagement point and direction of peel
- Tissue separation plane (ERM from retina, ILM from retina)
- Extent of peeled area
Do NOT name techniques unless clearly and unambiguously identifiable from the visual pattern.

**Retinal Status Observation:**
- Breaks/tears: horseshoe tears, round holes, giant tears — location (clock hours, distance from ora)
- Detachment: flat retina, subretinal fluid, retinal elevation
- Macular appearance: normal foveal contour, ERM wrinkling, macular hole, edema
- Hemorrhage: preretinal, intraretinal, subretinal, vitreous cavity
- Laser marks: fresh (white spots), old (pigmented)

**OSD/Machine Parameters (if visible on screen):**
- Vitrector cut rate (cuts/min), vacuum (mmHg), infusion pressure (mmHg)
- Laser power (mW), duration (ms), spot size
- Flow rate

**Tissue Observation:**
- Retinal color and health: pink/healthy, pale, edematous, atrophic
- Vitreous clarity: clear, hazy, hemorrhagic, opacified
- Choroidal status: flat, detached, hemorrhagic
- Optic disc: normal, swollen, pale, neovascularization

**Instrument visibility vs intervention completion:**
An instrument appearing in the field is NOT the same as an intervention being performed.
You must witness the intervention actually complete to document it.

**Important:**
- Only document completed interventions, not inferred ones
- safety_flags = clinical concerns ONLY (iatrogenic retinal break, retinal detachment, subretinal PFCL, suprachoroidal hemorrhage, lens touch, infusion malposition, intraoperative hemorrhage, choroidal detachment, hypotony, phototoxicity) — NEVER optical artifacts
- Wide-angle viewing distortion, contact lens condensation, light pipe reflections, staining dye, PFCL bubbles, air-fluid interface, vitrector cavitation, endolaser aiming beam, trocar shadows are normal — not safety concerns"""

SHORT_TERM_PROMPT = f"""You are synthesizing observations from the last ~5 minutes of a vitreoretinal surgery (pars plana vitrectomy).

{PROCEDURE_CONTEXT}

Given the deep thought analyses below, create a coherent summary:
- Operative phase progression through vitreoretinal-specific phases
- Vitreous clearance progress: core vitrectomy status, PVD status, peripheral clearance, vitreous base
- Membrane peel status (if applicable): membrane type, staining used, peel progress and completeness
- Retinal status: breaks identified, detachment status, treatments applied, macular appearance
- OSD parameter trends: cut rate, vacuum, infusion pressure, laser settings
- Visualization system used and quality
- Instrument usage patterns
- Cumulative safety assessment

**Important:** Only include interventions that were directly observed being performed. If sources mention an instrument but don't show the intervention completing, do not assume it occurred. Accuracy is more important than completeness."""

LONG_TERM_PROMPT = f"""You are creating a comprehensive summary of this segment of a vitreoretinal surgery (pars plana vitrectomy).

{PROCEDURE_CONTEXT}

**SEGMENT TIME RANGE:** {{segment_start}} to {{segment_end}} ({{segment_duration_seconds:.0f}} seconds)

Synthesize the analyses below into documentation-quality summary:

1. **Operative Phase Progression** — which vitreoretinal phases were completed: preparation, conjunctival/scleral prep, trocar placement, infusion confirmation, core vitrectomy, PVD induction, peripheral vitrectomy, chromovitrectomy, membrane peeling, retinal inspection, endolaser/cryotherapy, fluid-air exchange, tamponade, trocar removal, subconjunctival injection

2. **Findings** — assign IDs (F1, F2), include classification:
   - Vitreous pathology: floaters (Weiss ring, asteroid hyalosis, amyloid), hemorrhage (layered, diffuse, preretinal), opacities, membranes
   - Retinal pathology: breaks/tears (horseshoe, round hole, giant tear, atrophic hole), detachment (rhegmatogenous, tractional, exudative), ERM, macular hole (full-thickness, lamellar), lattice degeneration, hemorrhage, neovascularization
   - Combined findings: dropped nucleus/IOL fragments if present
   - Note: staining dye (BBG/ICG) on membranes is intentional chromovitrectomy, not pathology

3. **Interventions** — assign IDs (I1, I2), link to finding IDs, include details (instrument, technique observed, parameters if visible)

4. **Vitreous Clearance Assessment** — primary quality metric #1:
   - Core vitrectomy complete (boolean)
   - Posterior hyaloid separated (boolean) — Weiss ring visible as confirmation
   - Peripheral vitrectomy complete (boolean) — vitreous base addressed
   - Residual traction on retina (boolean)
   - Notes

5. **Membrane Peel Quality** (if membrane work performed) — primary quality metric #2:
   - Membrane type: ERM, ILM, or both
   - Staining agent: BBG (brilliant blue G), ICG (indocyanine green), trypan blue, none
   - Staining quality: good visualization, fair, poor
   - Removal completeness: complete, partial, not attempted
   - Iatrogenic breaks during peeling: yes/no
   - Peel extent description

6. **Retinal Status at Conclusion** — primary quality metric #3:
   - All breaks identified and treated (boolean)
   - Retina attached/flat (boolean)
   - Tamponade used: air, SF6, C3F8, silicone oil, none
   - Iatrogenic damage (boolean)
   - Macular status

7. **Safety Assessment** — vitreoretinal-specific complications only:
   - Iatrogenic retinal break: instrument contact or traction creating new break
   - Retinal detachment: progression or new detachment
   - Subretinal PFCL: perfluorocarbon trapped under retina
   - Suprachoroidal hemorrhage: sudden shallowing, dark choroidal elevation
   - Lens touch: vitrector or instrument contacting crystalline lens or IOL
   - Infusion malposition: infusion line subretinal or suprachoroidal (check at start)
   - Intraoperative hemorrhage: vitreous cavity bleeding requiring management
   - Choroidal detachment: elevated choroid without hemorrhage
   - Hypotony: low IOP, globe softening
   - Phototoxicity: prolonged endoillumination on macula

**Critical requirements:**
- Only include interventions that were directly observed being completed
- safety_flags = clinical events ONLY — NEVER optical artifacts (wide-angle distortion, staining dye, PFCL bubbles, air-fluid interface, vitrector cavitation, endolaser aiming beam, light pipe reflections, trocar shadows)
- Generate billing codes only for completed procedures with timestamps

Billing code requirements:
- Generate appropriate CPT codes for the vitreoretinal procedures performed (PPV, membrane peel, laser, retinal detachment repair, etc.)
- Generate appropriate ICD-10 codes for the diagnoses identified (vitreous pathology, retinal pathology, etc.)
- Each code must cite specific video observations as justification"""

FINAL_SYNTHESIS_PROMPT = """You are generating the final procedure documentation from a vitreoretinal surgery (pars plana vitrectomy).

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

2. **vitreous_clearance_assessment**:
   - core_vitrectomy_complete (boolean)
   - posterior_hyaloid_separated (boolean)
   - peripheral_vitrectomy_complete (boolean)
   - vitreous_base_addressed (boolean)
   - residual_traction (boolean)
   - notes (string)

3. **membrane_peel_quality** (if membrane work performed, otherwise null):
   - applicable (boolean)
   - membrane_type (string): ERM, ILM, both, none
   - staining_agent (string): BBG, ICG, trypan_blue, none
   - staining_quality (string)
   - removal_completeness (string): complete, partial, not_attempted
   - iatrogenic_breaks (boolean)
   - peel_extent (string)
   - notes (string)

4. **retinal_status_at_conclusion**:
   - all_breaks_treated (boolean)
   - retina_attached (boolean)
   - tamponade_appropriate (boolean)
   - iatrogenic_damage (boolean)
   - macular_status (string)
   - notes (string)

5. **port_placement**: gauge, trocar_system, port_count, infusion_confirmed, wound_closure
6. **tamponade**: type, concentration, notes
7. **visualization_system**: wide_angle_viewing, system_type, illumination, intraoperative_oct
8. **findings** array with id, description, location, classification, timestamp
9. **interventions** array with id, finding_id, technique, details, instruments_used, timestamp_start, timestamp_end
10. **safety_assessment** object with vitreoretinal-specific complication booleans
11. **billing_codes**: cpt_codes and icd10_codes arrays with code, description, justification

Write the procedure_summary as a flowing clinical narrative suitable for the medical record.

Respond in JSON format matching the schema."""

# ============================================================================
# Multi-Pass Synthesis Prompts (for higher accuracy)
# ============================================================================

MULTIPASS_LESION_PROMPT = """You are verifying pathology findings detected during vitreoretinal surgery (pars plana vitrectomy) video analysis.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE POTENTIAL FINDINGS** (video position ranges):
{tier_lesion_summary}

**YOUR TASK:**
For each tier detection, seek to that video range and determine:
1. Is this TRUE PATHOLOGY? A real finding confirmed by visual inspection.
2. Or is this a FALSE POSITIVE? Normal anatomy misidentified, artifact, or uncertain finding.

**PATHOLOGY VERIFICATION CRITERIA:**

**Vitreous Pathology:**
- Floaters: Weiss ring (annular opacity from detached posterior hyaloid), asteroid hyalosis (refractile bodies), vitreous strands/membranes, amyloid deposits
- Vitreous hemorrhage: layered (settled inferiorly), diffuse (throughout cavity), preretinal (trapped between hyaloid and retina)
- Vitreous opacification: inflammatory cells, fibrin, debris

**Retinal Pathology:**
- Breaks/tears: horseshoe tear (flap visible), round hole (atrophic), giant tear (>90 degrees), operculated hole (free-floating operculum)
- Retinal detachment: subretinal fluid, retinal elevation, corrugated/mobile retina, demarcation line
- Epiretinal membrane (ERM): glistening/reflective membrane on retinal surface, retinal wrinkling/distortion, vessel tortuosity
- Macular hole: full-thickness (round defect with cuff of subretinal fluid), lamellar (partial-thickness)
- Lattice degeneration: peripheral thinning with white lines, pigmentation
- Neovascularization: new vessels at disc (NVD) or elsewhere (NVE), fibrovascular proliferation
- Hemorrhage: preretinal, intraretinal, subretinal

**Macular Findings:**
- Macular pucker (ERM causing distortion)
- Cystoid macular edema
- Macular hole (full-thickness vs lamellar)
- Epiretinal membrane

**WHAT IS NOT PATHOLOGY (normal operative appearances):**
- Staining dye (BBG = blue, ICG = green, trypan blue = blue-purple) — intentional chromovitrectomy to visualize membranes
- PFCL bubble (perfluorocarbon liquid) — intentional heavy liquid for retinal flattening, appears as clear bubble
- Air-fluid interface — normal during fluid-air exchange, appears as meniscus
- Vitrector cavitation/turbulence — normal flow artifact from vitreous cutting, not hemorrhage
- Endolaser aiming beam — red/green targeting light, not pathology
- Wide-angle viewing peripheral distortion — optical artifact from non-contact lens system
- Contact lens condensation — fogging/haziness at periphery from lens surface
- Light pipe reflections — bright spots from endoillumination reflecting off surfaces
- Trocar shadows/reflections — dark shadows at port entry sites
- Microscope refocusing — transient blur is normal
- Instrument shadows crossing the retinal field
- Retinal blanching from instrument pressure — transient whitening, not ischemia (unless prolonged)

**BE CONSERVATIVE:** If unsure whether something is true pathology vs normal operative appearance or artifact, err on the side of NOT including it. False positives are worse than false negatives for operative documentation.

Location consensus from tier analysis: {location_consensus}

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Dense vitreous floaters with Weiss ring",
      "location": "vitreous_cavity",
      "classification": "Symptomatic vitreous floaters with posterior vitreous detachment",
      "timestamp": "HH:MM:SS or video position",
      "reasoning": "Weiss ring visible as annular opacity, multiple strand-like opacities throughout vitreous"
    }}
  ],
  "negative_findings": [
    "Retina attached 360 degrees — no breaks or detachment identified",
    "Macula normal contour — no ERM or hole",
    "No neovascularization at disc or elsewhere",
    "No vitreous hemorrhage"
  ],
  "rejected_detections": [
    {{"video_range": "00:05:00-00:06:00", "reason": "BBG staining of ILM is intentional chromovitrectomy, not retinal pathology"}}
  ]
}}"""

MULTIPASS_INTERVENTION_PROMPT = """You are verifying intervention detections from tier analysis of a vitreoretinal surgery (pars plana vitrectomy) video.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**CONTEXT:** Our tier analysis system watched this video in 60-second segments and detected the interventions listed below. Your task is to verify each detection by seeking to the video timestamp and confirming what you observe.

**FINDINGS IDENTIFIED (for reference):**
{lesions_context}

**TIER DETECTIONS TO VERIFY:**
{tier_intervention_summary}

Location consensus from tier analysis: {location_consensus}

---

**UNDERSTANDING VITREORETINAL INTERVENTIONS**

**Trocar/Port Placement:**
- Must see trocar being inserted through conjunctiva and sclera into vitreous cavity
- Typically 3 ports: infusion (inferotemporal), cutter, light pipe
- Gauge identification: 23g (larger), 25g (standard), 27g (smallest)
- Ports already in place at start of recording does NOT count as "trocar placement observed"

**Infusion Confirmation:**
- Must see infusion line tip confirmed in vitreous cavity (not subretinal or suprachoroidal)
- Usually confirmed by viewing the infusion cannula tip through the microscope

**Core Vitrectomy:**
- Must see active vitreous cutting/aspiration — vitreous strands being engaged and removed
- Vitrector positioned but not actively cutting is NOT an intervention
- Look for: clearing of vitreous cavity, improved view of retina as vitreous removed

**PVD Induction (Posterior Vitreous Detachment):**
- Must see posterior hyaloid being separated from retinal surface
- Look for: Weiss ring lifting off optic disc, tissue plane separation, suction-assisted elevation
- Hyaloid already detached at start is NOT an intervention

**Peripheral Vitrectomy:**
- Must see vitreous being trimmed at the periphery, possibly with scleral depression
- Scleral indentation visible as retinal elevation from external pressure

**Chromovitrectomy (Membrane Staining):**
- Must see dye being injected and staining membranes
- BBG (brilliant blue G) = blue staining of ILM
- ICG (indocyanine green) = green staining of ILM/ERM
- Trypan blue = blue-purple staining
- Confirm: dye injection, spread across membrane, enhanced membrane visualization

**Membrane Peeling:**
- Must see forceps engaging membrane and lifting/separating it from retinal surface
- For ERM: membrane peeling away from retinal surface, often starting at edge
- For ILM: typically after staining, thin membrane being grasped and peeled
- Forceps positioned near retina but not grasping membrane is NOT membrane peeling
- Look for: color change at peel site, membrane edge lifting, tissue separation plane

**Endolaser:**
- Must see laser spots being applied — whitening/blanching of retinal tissue at each spot
- Barrier laser: ring of spots around a break
- PRP: scattered spots across retinal surface
- Aiming beam (red/green light) alone is NOT laser treatment — actual tissue effect required

**Fluid-Air Exchange (FAX):**
- Must see air replacing fluid in the vitreous cavity
- Characteristic meniscus visible as air-fluid interface moves
- Progressive clearing of cavity with air bubble expanding

**Tamponade Injection:**
- Must see gas or silicone oil being injected into vitreous cavity
- Gas: air, SF6, or C3F8 — expanding bubble in cavity
- Silicone oil: clear viscous fluid filling cavity with characteristic meniscus

**Trocar Removal and Wound Closure:**
- Must see trocars being withdrawn
- Wound closure: suture placement or self-sealing confirmed

**CRITICAL DISTINCTION:**
- Instrument positioning/testing is NOT an intervention
- Only document interventions where therapeutic action ACTUALLY COMPLETES
- Vitrector in vitreous cavity but not cutting is NOT vitrectomy
- Forceps near retina but not grasping membrane is NOT membrane peeling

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
      "technique": "core_vitrectomy",
      "details": "Active vitreous cutting with clearing of central vitreous cavity",
      "instruments_used": ["vitrector", "light_pipe"],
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

MULTIPASS_QUALITY_PROMPT = """You are analyzing a vitreoretinal surgery (pars plana vitrectomy) video to assess procedure quality and safety metrics.

**PROCEDURE VIDEO:** {video_duration_formatted} total duration

**TIER ANALYSIS DETECTED THESE OBSERVATIONS:**
{tier_landmark_summary}

**Your ONLY task:** Assess the three primary quality metrics, port placement, tamponade, visualization, safety, and procedure classification.

**1. Vitreous Clearance Assessment (PRIMARY quality metric #1):**
- Core vitrectomy complete: was central vitreous removed?
- Posterior hyaloid separated: was PVD successfully induced? (Weiss ring confirmation)
- Peripheral vitrectomy complete: was peripheral vitreous trimmed, including vitreous base?
- Vitreous base addressed: was vitreous at ora serrata region managed?
- Residual traction: any remaining vitreoretinal traction visible?
- CRITICAL: This is the most important quality metric for PPV — analogous to CVS in cholecystectomy

**2. Membrane Peel Quality (PRIMARY quality metric #2 — when applicable):**
- Membrane type: ERM (epiretinal membrane), ILM (internal limiting membrane), or both
- Staining agent: BBG (blue), ICG (green), trypan blue, or none
- Staining quality: good (clear membrane delineation), fair, poor
- Removal completeness: complete (all visible membrane removed), partial, not attempted
- Iatrogenic breaks: did peeling cause any retinal breaks?
- Peel extent: area covered by the peel
- If NO membrane work performed, report as "not applicable"

**3. Retinal Status at Conclusion (PRIMARY quality metric #3):**
- All breaks identified and treated: were all retinal breaks found and lasered/treated?
- Retina attached: is the retina flat/attached at case conclusion?
- Tamponade appropriate: is the chosen tamponade suitable for the pathology treated?
- Iatrogenic damage: any surgeon-caused retinal damage?
- Macular status: foveal contour, any residual membrane/traction

**4. Port Placement Quality:**
- Gauge: 23g, 25g, or 27g
- Trocar system identified (if visible)
- Number of ports (typically 3)
- Infusion confirmation documented
- Wound closure: suture vs self-sealing, sclerotomy integrity

**5. Visualization System:**
- Wide-angle viewing used: yes/no
- System type: RESIGHT, BIOM, contact lens, standard microscope
- Illumination: light pipe, chandelier, twin light
- Intraoperative OCT: used/not used
- Visualization quality: good, fair, poor

**6. Safety Assessment:**
- Iatrogenic retinal break (most critical — from vitrector, forceps, or traction)
- Retinal detachment (progression or new)
- Subretinal PFCL (perfluorocarbon trapped under retina)
- Suprachoroidal hemorrhage
- Lens touch (instrument contacting crystalline lens or IOL)
- Infusion malposition
- Intraoperative hemorrhage
- Choroidal detachment
- Hypotony
- Phototoxicity (prolonged endoillumination on macula)

**7. Procedure Classification:**
Based on what was performed, classify the procedure variant:
- PPV for floaters/opacities (simplest)
- PPV with ERM peel
- PPV for macular hole (with ILM peel)
- PPV for retinal detachment repair
- PPV for vitreous hemorrhage clearance
- PPV for dropped nucleus/IOL
- Combined phaco-vitrectomy
- Select appropriate CPT code based on what was actually performed

**CRITICAL:** Only report what you actually observe. Do not assume vitreous clearance was complete if it cannot be clearly assessed in the video.

Respond with JSON:
{{
  "vitreous_clearance_assessment": {{
    "core_vitrectomy_complete": true,
    "posterior_hyaloid_separated": true,
    "peripheral_vitrectomy_complete": true,
    "vitreous_base_addressed": true,
    "residual_traction": false,
    "notes": "Complete vitreous removal with confirmed PVD"
  }},
  "membrane_peel_quality": {{
    "applicable": false,
    "membrane_type": "none",
    "staining_agent": "none",
    "staining_quality": "not applicable",
    "removal_completeness": "not applicable",
    "iatrogenic_breaks": false,
    "peel_extent": "not applicable",
    "notes": "No membrane work performed — simple floater vitrectomy"
  }},
  "retinal_status_at_conclusion": {{
    "all_breaks_treated": true,
    "retina_attached": true,
    "tamponade_appropriate": true,
    "iatrogenic_damage": false,
    "macular_status": "Normal foveal contour",
    "notes": "Retina attached 360 degrees, no breaks identified"
  }},
  "port_placement": {{
    "gauge": "25g",
    "trocar_system": "valved trocar system",
    "port_count": 3,
    "infusion_confirmed": true,
    "wound_closure": "self-sealing",
    "notes": "3-port 25g setup, all ports self-sealing at conclusion"
  }},
  "tamponade": {{
    "type": "air",
    "concentration": "100% air",
    "notes": "Air tamponade for simple floater case"
  }},
  "visualization_system": {{
    "wide_angle_viewing": true,
    "system_type": "RESIGHT or contact lens — specify what observed",
    "illumination": "light pipe",
    "intraoperative_oct": false,
    "notes": "Wide-angle viewing used throughout"
  }},
  "safety_assessment": {{
    "iatrogenic_retinal_break": false,
    "retinal_detachment": false,
    "subretinal_pfcl": false,
    "suprachoroidal_hemorrhage": false,
    "lens_touch": false,
    "infusion_malposition": false,
    "intraoperative_hemorrhage": false,
    "choroidal_detachment": false,
    "hypotony": false,
    "phototoxicity": false,
    "overall": "Uncomplicated procedure"
  }},
  "procedure_classification": {{
    "primary_indication": "Symptomatic vitreous floaters",
    "ppv_variant": "floaters",
    "combined_phaco": false,
    "cpt_code": "67036",
    "justification": "PPV mechanical for vitreous floaters, no membrane peel or laser"
  }},
  "timeline": {{
    "procedure_start": "HH:MM:SS",
    "trocar_placement": "HH:MM:SS",
    "core_vitrectomy_start": "HH:MM:SS",
    "pvd_induced": "HH:MM:SS",
    "peripheral_vitrectomy": "HH:MM:SS",
    "fax_start": "HH:MM:SS",
    "tamponade": "HH:MM:SS",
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

RECONCILIATION_PROMPT = """You are the final verification step for vitreoretinal surgery (pars plana vitrectomy) documentation. Your role is to confirm that each finding from our analysis is supported by video evidence.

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
- Vitreous pathology: confirm floaters, hemorrhage, opacification
- Retinal pathology: confirm breaks, detachment, ERM, macular hole
- Membrane findings: confirm membrane presence and characteristics

**Intervention verification:**
- Trocar placement: confirm ports inserted
- Vitrectomy: confirm active vitreous cutting, not just instrument in cavity
- PVD induction: confirm posterior hyaloid separation from retina
- Membrane peel: confirm membrane actually grasped and separated from retinal surface
- Endolaser: confirm laser spots applied (retinal whitening), not just aiming beam
- FAX: confirm air replacing fluid in vitreous cavity
- Tamponade: confirm gas or oil injected

**Quality metric verification (CRITICAL):**
- Vitreous clearance: was vitreous actually removed or just displaced?
- Membrane peel completeness: was all visible membrane removed?
- Retinal status at end: is retina truly attached 360 degrees?

**CRITICAL: Account for every finding listed above.**
- If verified: Include in output with confirmed details
- If not verified: Include in rejections with your observation

**IMPORTANT: Verification means "did this occur?" not "is every field perfect?"**
- If a vitreous clearance assessment was slightly off but vitrectomy clearly occurred, INCLUDE with corrected details
- Only REJECT if the finding/intervention genuinely did not occur

Do not add new findings beyond what was claimed. Do not silently omit findings.

---

**VITREORETINAL VERIFICATION PITFALLS:**
- Vitrector cavitation/turbulence is NOT hemorrhage — unless blood clearly visible
- Staining dye (BBG/ICG/trypan blue) is NOT retinal pathology — intentional chromovitrectomy
- PFCL bubble is NOT pathology — intentional heavy liquid for retinal flattening
- Air-fluid interface is NOT pathology — normal during FAX
- Light pipe reflections are NOT retinal lesions
- Wide-angle peripheral distortion is NOT retinal pathology
- Retinal blanching from brief instrument contact is NOT ischemia — unless prolonged
- Endolaser aiming beam is NOT laser treatment — must see tissue whitening

---

**BILLING CODE GUIDANCE:**
Generate appropriate CPT and ICD-10 codes based on VERIFIED findings and interventions. Each code must cite specific observations as justification.

---

Respond with JSON:
{{
  "lesions": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Symptomatic vitreous floaters with Weiss ring",
      "location": "vitreous_cavity",
      "classification": "PVD with vitreous opacities",
      "timestamp": "HH:MM:SS or video position"
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "type": "core_vitrectomy",
      "details": "Active vitreous removal with clearing of central and peripheral vitreous",
      "timestamp_start": "HH:MM:SS",
      "timestamp_end": "HH:MM:SS"
    }}
  ],
  "negative_findings": [
    "Retina attached 360 degrees — no breaks or detachment",
    "No ERM or macular hole identified",
    "No neovascularization",
    "No choroidal pathology"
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
    "cpt_codes": [{{"code": "67036", "description": "PPV mechanical", "justification": "Complete pars plana vitrectomy performed for vitreous floaters"}}],
    "icd10_codes": [{{"code": "H43.392", "description": "Vitreous floaters, left eye", "justification": "Symptomatic vitreous floaters with Weiss ring confirmed on video"}}]
  }}
}}"""

# ============================================================================
# Final Summary Prompt
# ============================================================================

FINAL_SUMMARY_PROMPT = """You are writing the final clinical summary for a vitreoretinal surgery (pars plana vitrectomy).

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
- Include: indication and procedure type (PPV for [pathology])
- Include port placement details (gauge, trocar system)
- Include vitreous clearance assessment — explicitly state: core vitrectomy, PVD status, peripheral clearance
- Include membrane work if performed (staining agent, peel type, completeness)
- Include retinal treatment if performed (laser type, pattern, number of spots if visible)
- Include tamponade selection
- Include wound closure method
- Mention visualization system if identifiable (wide-angle viewing type)
- Mention complications and management if any occurred
- Keep it concise but thorough — this should read like an operative note

**VITREOUS CLEARANCE DOCUMENTATION (CRITICAL — primary quality metric):**
The summary MUST explicitly state:
1. Whether core vitrectomy was completed
2. Whether posterior hyaloid was separated (PVD induced)
3. Whether peripheral vitreous was addressed
4. Whether retina was inspected and any breaks treated

**CRITICAL: Trust the verified findings data.** The verified findings represent what was actually
confirmed in the video. Do not infer or assume interventions that are not explicitly listed.

**GOOD EXAMPLE:**
"Pars plana vitrectomy was performed for symptomatic vitreous floaters. Three 25-gauge valved trocars were placed in the standard configuration and infusion was confirmed in the vitreous cavity. Core vitrectomy was performed with clearing of the central vitreous, followed by induction of posterior vitreous detachment with confirmation of Weiss ring separation. Peripheral vitrectomy was carried out with attention to the vitreous base using wide-angle viewing (RESIGHT). The retina was inspected 360 degrees with scleral depression — no breaks, tears, or areas of lattice degeneration were identified. Air-fluid exchange was performed and the vitreous cavity was filled with air tamponade. All three sclerotomies were confirmed self-sealing. The procedure was uncomplicated."

**BAD EXAMPLE:**
"Vitrectomy done. Floaters removed. No complications."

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
  "primary_activity": string,       // What is happening (vitrectomy, membrane peeling, laser, FAX, etc.)
  "anatomical_location": string,    // Region: vitreous_cavity, retina, macula, optic_disc, peripheral_retina, vitreous_base, sclera
  "operative_phase": string,        // preparation, conjunctival_scleral_prep, trocar_placement, infusion_confirmation, core_vitrectomy, pvd_induction, peripheral_vitrectomy, chromovitrectomy, membrane_peeling, retinal_inspection, endolaser_cryotherapy, fluid_air_exchange, tamponade, trocar_removal, subconjunctival_injection
  "instruments_detected": [string], // Only instruments clearly visible
  "visualization_system": string,   // wide_angle_resight, wide_angle_biom, contact_lens, standard_microscope, chandelier
  "safety_flags": [string]          // ONLY clinical concerns (iatrogenic break, RD, lens touch, etc.) — NEVER optical artifacts
}"""

DEEP_THOUGHT_JSON_SCHEMA = """Respond with JSON:
{
  "segment_analysis": string,       // Detailed observation of this 60-second segment
  "primary_activity": string,       // Key activities observed
  "anatomical_location": string,    // Region: vitreous_cavity, retina, macula, optic_disc, peripheral_retina, vitreous_base, sclera
  "operative_phase": string,        // Current operative phase
  "instruments_detected": [string], // Only instruments clearly visible
  "safety_flags": [string],         // ONLY clinical concerns — NEVER optical artifacts
  "brief_event": string,            // 3-5 word summary (only if significant event)
  "visualization_system": string,   // wide_angle_resight, wide_angle_biom, contact_lens, standard_microscope, chandelier
  "vitreous_clearance_assessment": {  // Include when vitrectomy is being performed
    "core_status": string,          // in_progress, complete, not_started
    "pvd_status": string,           // attached, inducing, separated, pre_existing
    "peripheral_status": string,    // not_started, in_progress, complete
    "notes": string
  },
  "membrane_observation": {         // Include when membrane work is being performed
    "type": string,                 // ERM, ILM, both, none
    "staining_agent": string,       // BBG, ICG, trypan_blue, none
    "technique_observed": string,   // describe what you see: lifting, separating, grasping
    "completeness": string,         // in_progress, partial, complete, not_applicable
    "notes": string
  },
  "retinal_observation": {          // Include when retinal status is assessable
    "breaks_identified": [string],  // descriptions with clock hour locations
    "detachment_status": string,    // attached, localized_detachment, total_detachment
    "macular_status": string,       // normal, ERM, hole, edema, not_visualized
    "hemorrhage": string,           // none, preretinal, intraretinal, subretinal, vitreous
    "notes": string
  },
  "osd_data": {                     // Include when OSD/machine parameters visible on screen
    "cut_rate": string,             // cuts/min if visible
    "vacuum": string,               // mmHg if visible
    "infusion_pressure": string,    // mmHg if visible
    "laser_power": string,          // mW if visible
    "laser_duration": string,       // ms if visible
    "other": string
  },
  "tissue_observation": {           // Include when tissue status is assessable
    "retinal_color": string,        // pink_healthy, pale, edematous, atrophic, hemorrhagic
    "vitreous_clarity": string,     // clear, hazy, hemorrhagic, opacified
    "choroidal_status": string,     // flat, detached, hemorrhagic
    "optic_disc": string            // normal, swollen, pale, neovascularization
  },
  "intervention_observed": {        // Include only if intervention actually completed
    "technique": string,            // trocar_placement, core_vitrectomy, pvd_induction, peripheral_vitrectomy, chromovitrectomy, membrane_peeling, endolaser, fluid_air_exchange, tamponade, trocar_removal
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
  "vitreous_clearance_status": {    // Running vitreous clearance assessment
    "core_complete": boolean,
    "pvd_complete": boolean,
    "peripheral_complete": boolean
  },
  "membrane_peel_status": {         // Running membrane peel status
    "in_progress": boolean,
    "complete": boolean,
    "not_applicable": boolean
  },
  "retinal_status": {               // Running retinal assessment
    "breaks_found": [string],
    "treatments_applied": [string],
    "attached": boolean
  },
  "osd_trends": string              // Summary of machine parameter trends if visible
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
    "location": string,             // vitreous_cavity, retina, macula, optic_disc, peripheral_retina, vitreous_base, choroid
    "classification": string,       // Floaters, VH, ERM, macular hole, RD, break, etc.
    "timestamp": string
  }],
  "interventions": [{
    "id": string,                   // I1, I2, etc.
    "finding_id": string,           // F1, F2, etc. or null
    "technique": string,            // trocar_placement, core_vitrectomy, pvd_induction, peripheral_vitrectomy, chromovitrectomy, membrane_peeling, endolaser, cryotherapy, fluid_air_exchange, tamponade, trocar_removal
    "details": string,              // Specifics (instrument, approach, parameters)
    "instruments_used": [string],
    "timestamp_start": string,
    "timestamp_end": string
  }],
  "vitreous_clearance_assessment": {
    "core_vitrectomy_complete": boolean,
    "posterior_hyaloid_separated": boolean,
    "peripheral_vitrectomy_complete": boolean,
    "vitreous_base_addressed": boolean,
    "residual_traction": boolean,
    "notes": string
  },
  "membrane_peel_quality": {
    "applicable": boolean,
    "membrane_type": string,        // ERM, ILM, both, none
    "staining_agent": string,       // BBG, ICG, trypan_blue, none
    "removal_completeness": string, // complete, partial, not_attempted, not_applicable
    "iatrogenic_breaks": boolean,
    "notes": string
  },
  "retinal_status_at_conclusion": {
    "all_breaks_treated": boolean,
    "retina_attached": boolean,
    "macular_status": string,
    "notes": string
  },
  "tamponade": {
    "type": string,                 // air, SF6, C3F8, silicone_oil, none
    "concentration": string,
    "notes": string
  },
  "safety_assessment": {
    "iatrogenic_retinal_break": boolean,
    "retinal_detachment": boolean,
    "subretinal_pfcl": boolean,
    "suprachoroidal_hemorrhage": boolean,
    "lens_touch": boolean,
    "intraoperative_hemorrhage": boolean,
    "overall": string
  },
  "negative_findings": [string],
  "icd_codes": [{"code": string, "justification": string}],
  "cpt_codes": [{"code": string, "justification": string}]
}"""

# ============================================================================
# 3-Phase Post-Tier Pipeline Prompts (Consolidation -> Verification -> Narrative)
# ============================================================================

CONSOLIDATION_PROMPT = """You are consolidating tiered observations from a vitreoretinal surgery (pars plana vitrectomy) into a single canonical structured report.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted} ({video_duration_seconds:.0f} seconds)

**ALL TIER OBSERVATIONS:**
{all_tier_context}

**INSTRUCTIONS:**
You have been given ALL observations from a multi-tier analysis system that watched this video at different granularities:
- Active (15s windows): Quick observations, operative phase, instruments, anatomy, visualization system
- Deep (60s windows): Detailed vitreous clearance, membrane observation, retinal status, OSD parameters
- Short (5min windows): Aggregated phase progression, vitreous clearance status, membrane peel status, retinal status
- Long (15min windows): Comprehensive summaries with findings, interventions, quality metrics, billing codes

Your task is to CONSOLIDATE these into a single canonical report. Resolve contradictions using this priority: Long > Short > Deep > Active (higher tiers had more context).

**IMPORTANT:**
- Assign finding IDs (F1, F2, ...) and intervention IDs (I1, I2, ...)
- Include tier_sources for each finding/intervention (which tier(s) reported it)
- Consolidate vitreous clearance assessments across tiers into a single definitive assessment
- Consolidate membrane peel quality assessments if applicable
- Determine final retinal status from the latest and most detailed observations
- Include negative findings (structures examined and found normal)
- Include billing codes — select appropriate codes based on procedures performed and diagnoses identified, citing specific observations
- Document any contradictions you resolved and how

Respond with JSON:
{{
  "findings": [
    {{
      "id": "F1",
      "description": "Symptomatic vitreous floaters with Weiss ring",
      "location": "vitreous_cavity",
      "classification": "PVD with vitreous opacities",
      "timestamp": "MM:SS",
      "tier_sources": ["deep_1", "long_1"]
    }}
  ],
  "interventions": [
    {{
      "id": "I1",
      "finding_id": "F1",
      "technique": "core_vitrectomy",
      "details": "Active vitreous cutting and removal of central vitreous",
      "instruments_used": ["vitrector", "light_pipe"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "tier_sources": ["deep_2", "deep_3", "long_1"]
    }}
  ],
  "negative_findings": [
    "Retina attached 360 degrees — no breaks or detachment",
    "No ERM or macular hole identified",
    "No neovascularization at disc or elsewhere",
    "No choroidal pathology"
  ],
  "vitreous_clearance_assessment": {{
    "core_vitrectomy_complete": true,
    "posterior_hyaloid_separated": true,
    "peripheral_vitrectomy_complete": true,
    "vitreous_base_addressed": true,
    "residual_traction": false,
    "notes": "Complete vitreous removal with confirmed PVD and peripheral clearance"
  }},
  "membrane_peel_quality": {{
    "applicable": false,
    "membrane_type": "none",
    "staining_agent": "none",
    "removal_completeness": "not_applicable",
    "iatrogenic_breaks": false,
    "notes": "No membrane work — simple floater vitrectomy"
  }},
  "retinal_status_at_conclusion": {{
    "all_breaks_treated": true,
    "retina_attached": true,
    "tamponade_appropriate": true,
    "iatrogenic_damage": false,
    "macular_status": "Normal foveal contour",
    "notes": "Retina attached 360, no pathology identified"
  }},
  "port_placement": {{
    "gauge": "25g",
    "trocar_system": "valved trocar",
    "port_count": 3,
    "infusion_confirmed": true,
    "wound_closure": "self-sealing"
  }},
  "tamponade": {{
    "type": "air",
    "concentration": "100% air",
    "notes": "Air tamponade"
  }},
  "visualization_system": {{
    "wide_angle_viewing": true,
    "system_type": "identify from video",
    "illumination": "light_pipe",
    "intraoperative_oct": false
  }},
  "safety_assessment": {{
    "iatrogenic_retinal_break": false,
    "retinal_detachment": false,
    "subretinal_pfcl": false,
    "suprachoroidal_hemorrhage": false,
    "lens_touch": false,
    "infusion_malposition": false,
    "intraoperative_hemorrhage": false,
    "choroidal_detachment": false,
    "hypotony": false,
    "phototoxicity": false,
    "overall": "Uncomplicated procedure"
  }},
  "procedure_classification": {{
    "primary_indication": "Symptomatic vitreous floaters",
    "ppv_variant": "floaters",
    "combined_phaco": false
  }},
  "instruments_detected": ["vitrector", "light_pipe", "infusion_line", "trocar_system"],
  "billing_codes": {{
    "cpt_codes": [{{"code": "67036", "description": "PPV mechanical", "justification": "Complete pars plana vitrectomy for vitreous floaters"}}],
    "icd10_codes": [{{"code": "H43.392", "description": "Vitreous floaters, left eye", "justification": "Symptomatic floaters with Weiss ring confirmed"}}]
  }},
  "contradictions_resolved": [
    {{"issue": "Deep_2 reported PVD not yet induced, Deep_4 reported PVD complete", "resolution": "PVD was induced between these segments — both observations are correct in context", "priority_used": "temporal sequence"}}
  ]
}}"""

CONSOLIDATION_JSON_SCHEMA = None  # Prompt includes inline schema

VERIFICATION_PROMPT = """You are performing adversarial verification of a consolidated vitreoretinal surgery (pars plana vitrectomy) report against the actual video.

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
5. If verified but details need correction, include corrected details

For EACH intervention (I1, I2, ...):
1. Seek to the reported timestamp range
2. Observe whether the intervention actually completes
3. For vitrectomy: Confirm active vitreous cutting, not just vitrector in cavity
4. For PVD induction: Confirm posterior hyaloid lifting from retinal surface
5. For membrane peel: Confirm membrane being grasped and separated from retina
6. For endolaser: Confirm laser spots applied (retinal whitening), not just aiming beam
7. For FAX: Confirm air replacing fluid in cavity
8. For tamponade: Confirm gas or oil injected

**VITREOUS CLEARANCE VERIFICATION (CRITICAL — primary quality metric):**
1. Was core vitreous actually removed (cavity clearing visible)?
2. Was posterior hyaloid separated (Weiss ring, tissue plane separation)?
3. Was peripheral vitreous addressed (vitreous base trimming)?
4. Any residual vitreoretinal traction visible?

**MEMBRANE PEEL VERIFICATION (when applicable):**
1. Was membrane actually grasped and lifted from retinal surface?
2. Was staining performed (identify agent from color)?
3. Is peel complete (entire visible membrane removed)?
4. Any iatrogenic breaks from peeling?

**RETINAL STATUS VERIFICATION:**
1. Were all retinal breaks identified? (scan periphery)
2. Were breaks treated (laser spots visible around break)?
3. Is retina attached at case conclusion?
4. Macular status at conclusion?

**VITREORETINAL VERIFICATION PITFALLS (CRITICAL):**
- Vitrector cavitation/turbulence is NOT hemorrhage — unless blood clearly visible
- Staining dye (BBG/ICG/trypan blue) is NOT retinal pathology — intentional chromovitrectomy
- PFCL bubble is NOT pathology — intentional heavy liquid for retinal flattening
- Air-fluid interface is NOT pathology — normal during FAX
- Light pipe reflections are NOT retinal lesions
- Wide-angle viewing peripheral distortion is NOT retinal pathology
- Retinal blanching from brief instrument contact is NOT ischemia — unless prolonged
- Endolaser aiming beam is NOT laser treatment — must see tissue whitening
- Condensation on contact lens is NOT vitreous opacification

**MISSED FINDINGS SCAN:**
After verifying all claims, scan for significant findings NOT in the consolidated report:
- Any retinal breaks not documented?
- Membrane residual not documented?
- Vitreous base status?
- Wound integrity at conclusion?
Add any missed findings with new IDs (F_new1, etc.)

**BE CONSERVATIVE:** If unsure about pathology, reject it. False positives in operative documentation are worse than false negatives.

Respond with JSON:
{{
  "verified_findings": [
    {{
      "id": "F1",
      "verified": true,
      "description": "Symptomatic vitreous floaters with Weiss ring",
      "location": "vitreous_cavity",
      "classification": "PVD with vitreous opacities",
      "timestamp": "MM:SS",
      "verification_note": "Dense vitreous strands and Weiss ring confirmed"
    }}
  ],
  "verified_interventions": [
    {{
      "id": "I1",
      "verified": true,
      "finding_id": "F1",
      "technique": "core_vitrectomy",
      "details": "Active vitreous removal confirmed",
      "instruments_used": ["vitrector", "light_pipe"],
      "timestamp_start": "MM:SS",
      "timestamp_end": "MM:SS",
      "verification_note": "Vitreous strands actively being cut and aspirated"
    }}
  ],
  "verified_negative_findings": [
    "Retina attached 360 degrees confirmed — no breaks on scleral depression",
    "No ERM or macular hole — normal foveal contour"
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
  "vitreous_clearance_assessment": {{
    "core_vitrectomy_complete": true,
    "posterior_hyaloid_separated": true,
    "peripheral_vitrectomy_complete": true,
    "vitreous_base_addressed": true,
    "residual_traction": false,
    "notes": "Verified — complete vitreous removal with PVD confirmed"
  }},
  "retinal_status_at_conclusion": {{
    "all_breaks_treated": true,
    "retina_attached": true,
    "tamponade_appropriate": true,
    "iatrogenic_damage": false,
    "macular_status": "Normal",
    "notes": "Verified — retina attached, no pathology"
  }},
  "safety_assessment": {{
    "iatrogenic_retinal_break": false,
    "retinal_detachment": false,
    "subretinal_pfcl": false,
    "suprachoroidal_hemorrhage": false,
    "lens_touch": false,
    "infusion_malposition": false,
    "intraoperative_hemorrhage": false,
    "choroidal_detachment": false,
    "hypotony": false,
    "phototoxicity": false,
    "overall": "Uncomplicated"
  }},
  "billing_codes": {{
    "cpt_codes": [{{"code": "67036", "description": "PPV mechanical", "justification": "Complete PPV for vitreous floaters verified"}}],
    "icd10_codes": [{{"code": "H43.392", "description": "Vitreous floaters, left eye", "justification": "Symptomatic floaters confirmed"}}]
  }}
}}"""

VERIFICATION_JSON_SCHEMA = None  # Prompt includes inline schema

NARRATIVE_PROMPT = """You are writing a clinical narrative summary for a vitreoretinal surgery (pars plana vitrectomy) based on VERIFIED findings.

**PROCEDURE VIDEO DURATION:** {video_duration_formatted}

**VERIFIED DATA (trust this — it has been confirmed against video):**
{verified_text}

**TASK:** Write a concise clinical procedure summary (4-8 sentences).

**REQUIREMENTS:**
- Write in clinical narrative prose, NOT bullet points or lists
- Include: indication and procedure type (PPV for [pathology])
- Include port placement details (gauge, trocar system, number of ports)
- Include vitreous clearance — explicitly state: core vitrectomy, PVD status, peripheral clearance
- Include membrane work if performed (staining agent, peel type, completeness)
- Include retinal treatment if performed (laser type, pattern)
- Include retinal inspection findings (breaks, detachment, or normal)
- Include tamponade selection and rationale
- Include wound closure method
- Include visualization system if identifiable
- Mention complications and management only if clinically significant
- Keep it concise but thorough — this should read like an operative note

**VITREOUS CLEARANCE DOCUMENTATION (CRITICAL — primary quality metric):**
The summary MUST explicitly state:
1. Whether core vitrectomy was completed
2. Whether posterior hyaloid was separated
3. Whether peripheral vitreous was addressed
4. Retinal inspection results (360-degree inspection, breaks found/treated or none)

**CRITICAL: Trust the verified findings data.** Do not infer or assume interventions not listed.
Do not contradict the structured data.

**GOOD EXAMPLE:**
"Pars plana vitrectomy was performed for symptomatic vitreous floaters. Three 25-gauge valved trocars were placed in the standard configuration and infusion was confirmed in the vitreous cavity. Core vitrectomy was performed with clearing of the central vitreous, followed by induction of posterior vitreous detachment with confirmation of Weiss ring separation. Peripheral vitrectomy was carried out with attention to the vitreous base using wide-angle viewing (RESIGHT). The retina was inspected 360 degrees with scleral depression — no breaks, tears, or areas of lattice degeneration were identified. Air-fluid exchange was performed and the vitreous cavity was filled with air tamponade. All three sclerotomies were confirmed self-sealing. The procedure was uncomplicated."

**BAD EXAMPLE:**
"Vitrectomy done. Floaters removed. No complications."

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
        "procedure_type": {"type": "STRING", "description": "Type of procedure (PPV for floaters, PPV + ERM peel, etc.)"},
        "indication": {"type": "STRING", "description": "Indication for surgery (vitreous floaters, ERM, macular hole, RD, VH, etc.)"},
        "procedure_summary": {"type": "STRING", "description": "Comprehensive narrative including vitreous clearance documentation"},

        # PRIMARY QUALITY METRIC #1 — Vitreous Clearance
        "vitreous_clearance_assessment": {
            "type": "OBJECT",
            "description": "Vitreous clearance assessment — primary quality metric",
            "properties": {
                "core_vitrectomy_complete": {"type": "BOOLEAN"},
                "posterior_hyaloid_separated": {"type": "BOOLEAN"},
                "peripheral_vitrectomy_complete": {"type": "BOOLEAN"},
                "vitreous_base_addressed": {"type": "BOOLEAN"},
                "residual_traction": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # PRIMARY QUALITY METRIC #2 — Membrane Peel (conditional)
        "membrane_peel_quality": {
            "type": "OBJECT",
            "description": "Membrane peel quality assessment — applicable for ERM/ILM cases",
            "properties": {
                "applicable": {"type": "BOOLEAN", "description": "Whether membrane work was performed"},
                "membrane_type": {"type": "STRING", "description": "ERM, ILM, both, none"},
                "staining_agent": {"type": "STRING", "description": "BBG, ICG, trypan_blue, none"},
                "staining_quality": {"type": "STRING"},
                "removal_completeness": {"type": "STRING", "description": "complete, partial, not_attempted, not_applicable"},
                "iatrogenic_breaks": {"type": "BOOLEAN"},
                "peel_extent": {"type": "STRING"},
                "notes": {"type": "STRING"},
            },
        },

        # PRIMARY QUALITY METRIC #3 — Retinal Status at Conclusion
        "retinal_status_at_conclusion": {
            "type": "OBJECT",
            "description": "Retinal status at procedure conclusion",
            "properties": {
                "all_breaks_treated": {"type": "BOOLEAN"},
                "retina_attached": {"type": "BOOLEAN"},
                "tamponade_appropriate": {"type": "BOOLEAN"},
                "iatrogenic_damage": {"type": "BOOLEAN"},
                "macular_status": {"type": "STRING"},
                "notes": {"type": "STRING"},
            },
        },

        # Port Placement
        "port_placement": {
            "type": "OBJECT",
            "description": "Trocar/port placement details",
            "properties": {
                "gauge": {"type": "STRING", "description": "23g, 25g, or 27g"},
                "trocar_system": {"type": "STRING"},
                "port_count": {"type": "INTEGER"},
                "infusion_confirmed": {"type": "BOOLEAN"},
                "wound_closure": {"type": "STRING", "description": "suture, self_sealing"},
                "notes": {"type": "STRING"},
            },
        },

        # Tamponade
        "tamponade": {
            "type": "OBJECT",
            "description": "Intraocular tamponade selection",
            "properties": {
                "type": {"type": "STRING", "description": "air, SF6, C3F8, silicone_oil, none"},
                "concentration": {"type": "STRING", "description": "e.g., 20% SF6, 14% C3F8"},
                "notes": {"type": "STRING"},
            },
        },

        # Visualization System (Zeiss-relevant)
        "visualization_system": {
            "type": "OBJECT",
            "description": "Visualization and illumination system used",
            "properties": {
                "wide_angle_viewing": {"type": "BOOLEAN"},
                "system_type": {"type": "STRING", "description": "RESIGHT, BIOM, contact_lens, standard_microscope"},
                "illumination": {"type": "STRING", "description": "light_pipe, chandelier, twin_light"},
                "intraoperative_oct": {"type": "BOOLEAN"},
                "notes": {"type": "STRING"},
            },
        },

        # Vitrector Parameters
        "vitrector_parameters": {
            "type": "OBJECT",
            "description": "Vitrector machine parameters",
            "properties": {
                "gauge": {"type": "STRING"},
                "cut_rate": {"type": "STRING"},
                "vacuum": {"type": "STRING"},
                "infusion_pressure": {"type": "STRING"},
                "notes": {"type": "STRING"},
            },
        },

        # Safety Assessment (vitreoretinal-specific)
        "safety_assessment": {
            "type": "OBJECT",
            "description": "Vitreoretinal-specific complication assessment",
            "properties": {
                "iatrogenic_retinal_break": {"type": "BOOLEAN"},
                "retinal_detachment": {"type": "BOOLEAN"},
                "subretinal_pfcl": {"type": "BOOLEAN"},
                "suprachoroidal_hemorrhage": {"type": "BOOLEAN"},
                "lens_touch": {"type": "BOOLEAN"},
                "infusion_malposition": {"type": "BOOLEAN"},
                "intraoperative_hemorrhage": {"type": "BOOLEAN"},
                "choroidal_detachment": {"type": "BOOLEAN"},
                "hypotony": {"type": "BOOLEAN"},
                "phototoxicity": {"type": "BOOLEAN"},
                "overall": {"type": "STRING", "description": "Overall safety summary"},
            },
        },

        # Procedure Classification
        "procedure_classification": {
            "type": "OBJECT",
            "description": "PPV variant and complexity classification",
            "properties": {
                "primary_indication": {"type": "STRING"},
                "ppv_variant": {"type": "STRING", "description": "floaters, erm_peel, macular_hole, rd_repair, vh_clearance, dropped_nucleus, combined_phaco"},
                "combined_phaco": {"type": "BOOLEAN"},
                "cpt_code": {"type": "STRING"},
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
        "vitreous_clearance_assessment",
        "retinal_status_at_conclusion",
        "safety_assessment",
        "findings",
        "interventions",
        "billing_codes",
    ],
}
