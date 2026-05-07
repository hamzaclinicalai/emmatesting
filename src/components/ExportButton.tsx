import { useState, useRef, useEffect } from "react";
import { save } from "@tauri-apps/plugin-dialog";
import { writeTextFile, writeFile } from "@tauri-apps/plugin-fs";
import { Download } from "lucide-react";
import type { FinalAnalysis, Finding, Intervention } from "../types";
import { exportPdf, type TierResultSets } from "../utils/exportPdf";

type ExportFormat = "pdf" | "json" | "csv" | "xml";

// ── Helpers ──────────────────────────────────────────────────────────

function escapeCSV(val: string): string {
  if (val.includes(",") || val.includes('"') || val.includes("\n")) {
    return `"${val.replace(/"/g, '""')}"`;
  }
  return val;
}

function escapeXML(val: string): string {
  return val.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function xmlTag(tag: string, val: string): string {
  return `<${tag}>${escapeXML(val)}</${tag}>`;
}

function xmlOptTag(tag: string, val?: string | number | boolean | null): string {
  if (val == null || val === "") return "";
  return `      ${xmlTag(tag, String(val))}`;
}

function getTech(t?: string | { type?: string }): string {
  if (!t) return "";
  return typeof t === "string" ? t : t.type ?? "";
}

function getLoc(f: Finding): string {
  if (f.vessel) return f.vessel;
  if (!f.location) return "";
  return typeof f.location === "string" ? f.location : f.location.segment ?? "";
}

function csvRow(...vals: (string | number | boolean | null | undefined)[]): string {
  return vals.map((v) => escapeCSV(v == null ? "" : String(v))).join(",");
}

// ── JSON ─────────────────────────────────────────────────────────────

function toJSON(data: FinalAnalysis, tierResults?: TierResultSets): string {
  const full: Record<string, unknown> = { ...data };
  if (tierResults) {
    full.tier_results = {
      active: tierResults.active ?? [],
      deep: tierResults.deep ?? [],
      short: tierResults.short ?? [],
      long: tierResults.long ?? [],
    };
  }
  return JSON.stringify(full, null, 2);
}

// ── CSV ──────────────────────────────────────────────────────────────

function toCSV(data: FinalAnalysis, tierResults?: TierResultSets): string {
  const lines: string[] = [];

  // Summary
  lines.push("# Procedure Summary");
  lines.push(escapeCSV(data.procedure_summary));
  lines.push("");

  // Findings
  lines.push("# Findings");
  lines.push("ID,Location,Description,Classification,Vessel,Stenosis%,ACC/AHA,TIMI,Calcification,Paris,NICE,JNET,Size_mm,Morphology,Timestamp,Verified");
  for (const f of data.findings) {
    lines.push(csvRow(
      f.finding_id ?? f.lesion_id ?? f.id,
      getLoc(f),
      f.description,
      f.outerbridge_grade ?? f.paris_classification ?? f.classification,
      f.vessel,
      f.stenosis_percent,
      f.acc_aha_type,
      f.timi_flow,
      f.calcification,
      f.paris_classification,
      f.nice_type,
      f.jnet_type,
      f.size_mm,
      f.morphology,
      f.timestamp,
      f.verified,
    ));
  }
  lines.push("");

  // Interventions
  lines.push("# Interventions");
  lines.push("Technique,Finding_ID,Device,Details,Instruments,Samples,Bleeding,Biopsy_Type,Clip_Count,Structure,TIMI_Pre,TIMI_Post,Start,End,Verified");
  for (const i of data.interventions) {
    lines.push(csvRow(
      getTech(i.technique),
      i.finding_id ?? i.lesion_id,
      i.device,
      i.details,
      i.instruments?.join("; "),
      i.samples_count,
      i.bleeding_severity,
      i.biopsy_type,
      i.clip_count,
      i.structure,
      i.timi_flow_pre,
      i.timi_flow_post,
      i.timestamp_start,
      i.timestamp_end,
      i.verified,
    ));
  }
  lines.push("");

  // Safety Flags
  if (data.safety_flags.length > 0) {
    lines.push("# Safety Flags");
    lines.push("Timestamp,Flag");
    for (const s of data.safety_flags) lines.push(csvRow(s.timestamp, s.flag));
    lines.push("");
  }

  // Negative Findings
  if ((data.negative_findings ?? []).length > 0) {
    lines.push("# Negative Findings");
    for (const nf of data.negative_findings!) lines.push(escapeCSV(nf));
    lines.push("");
  }

  // Major Events
  if ((data.major_events ?? []).length > 0) {
    lines.push("# Major Events");
    lines.push("Timestamp,Description");
    for (const e of data.major_events!) lines.push(csvRow(e.timestamp, e.description));
    lines.push("");
  }

  // Quality Metrics
  if (data.quality_metrics) {
    const qm = data.quality_metrics;
    lines.push("# Quality Metrics");
    if (qm.bowel_prep) {
      lines.push(csvRow("Bowel Prep Overall", qm.bowel_prep.overall));
      lines.push(csvRow("BBPS Total", qm.bowel_prep.total_score));
      lines.push(csvRow("BBPS Right", qm.bowel_prep.right_colon));
      lines.push(csvRow("BBPS Transverse", qm.bowel_prep.transverse_colon));
      lines.push(csvRow("BBPS Left", qm.bowel_prep.left_colon));
    }
    if (qm.exam_completeness) {
      lines.push(csvRow("Cecum Reached", qm.exam_completeness.cecum_reached));
      lines.push(csvRow("Terminal Ileum", qm.exam_completeness.terminal_ileum_intubated));
      lines.push(csvRow("Retroflexion", qm.exam_completeness.retroflexion_performed));
      if (qm.exam_completeness.landmarks_seen?.length) lines.push(csvRow("Landmarks", qm.exam_completeness.landmarks_seen.join("; ")));
    }
    if (qm.withdrawal_time_seconds != null) lines.push(csvRow("Withdrawal Time (s)", qm.withdrawal_time_seconds));
    if (qm.total_polyp_count != null) lines.push(csvRow("Total Polyps", qm.total_polyp_count));
    lines.push("");
  }

  // Cath Lab
  if (data.cath_lab_quality) {
    const cl = data.cath_lab_quality;
    lines.push("# Cath Lab Metrics");
    lines.push(csvRow("Fluoroscopy Time", cl.fluoroscopy_time ?? cl.fluoroscopy_time_estimate));
    lines.push(csvRow("Contrast", cl.contrast_volume ?? cl.contrast_observations));
    lines.push(csvRow("Radiation Dose", cl.radiation_dose ?? cl.radiation_dose_reading));
    if (cl.cine_runs_count != null) lines.push(csvRow("Cine Runs", cl.cine_runs_count));
    lines.push("");
  }

  // CVS
  if (data.critical_view_of_safety) {
    const cvs = data.critical_view_of_safety;
    lines.push("# Critical View of Safety");
    lines.push(csvRow("CVS Achieved", cvs.cvs_achieved));
    lines.push(csvRow("Calot Triangle Cleared", cvs.calot_triangle_cleared));
    lines.push(csvRow("Two Structures ID'd", cvs.two_structures_identified));
    lines.push(csvRow("Lower 1/3 Separated", cvs.lower_third_separated));
    lines.push(csvRow("Doublet View", cvs.doublet_view_documented));
    if (cvs.notes) lines.push(csvRow("Notes", cvs.notes));
    lines.push("");
  }

  if (data.gallbladder_grading) {
    const gg = data.gallbladder_grading;
    lines.push("# Gallbladder Grading");
    lines.push(csvRow("Parkland Grade", gg.parkland_grade));
    lines.push(csvRow("Inflammation", gg.inflammation_severity));
    lines.push(csvRow("Adhesions", gg.adhesion_severity));
    lines.push("");
  }

  if (data.conversion_to_open) {
    lines.push(csvRow("Conversion to Open", data.conversion_to_open.converted));
    if (data.conversion_to_open.reason) lines.push(csvRow("Conversion Reason", data.conversion_to_open.reason));
  }
  if (data.cholangiogram_performed != null) lines.push(csvRow("Cholangiogram", data.cholangiogram_performed));

  // Vessel Survey
  if (data.vessel_survey) {
    const vs = data.vessel_survey;
    lines.push("# Vessel Survey");
    if (vs.dominance) lines.push(csvRow("Dominance", vs.dominance));
    if (vs.vessels_interrogated?.length) lines.push(csvRow("Vessels", vs.vessels_interrogated.join("; ")));
    if (vs.survey_complete != null) lines.push(csvRow("Survey Complete", vs.survey_complete));
    if (vs.projections_used?.length) lines.push(csvRow("Projections", vs.projections_used.join("; ")));
    if (vs.collaterals_observed) lines.push(csvRow("Collaterals", vs.collaterals_observed));
    lines.push("");
  }

  // Vascular Access
  if (data.vascular_access) {
    const va = data.vascular_access;
    lines.push("# Vascular Access");
    if (va.access_site) lines.push(csvRow("Access Site", va.access_site));
    if (va.sheath_size) lines.push(csvRow("Sheath", va.sheath_size));
    if (va.guide_catheter) lines.push(csvRow("Guide Catheter", va.guide_catheter));
    if (va.diagnostic_catheters?.length) lines.push(csvRow("Diagnostic Catheters", va.diagnostic_catheters.join("; ")));
    lines.push("");
  }

  // Compartment Completeness
  if (data.compartment_completeness) {
    lines.push("# Compartment Completeness");
    lines.push("Compartment,Inspected,Confidence");
    for (const [name, val] of Object.entries(data.compartment_completeness)) {
      if (typeof val === "boolean") {
        lines.push(csvRow(name, val));
      } else if (val && typeof val === "object") {
        lines.push(csvRow(name, val.inspected, val.confidence));
      }
    }
    lines.push("");
  }

  // Standard of Care
  if (data.standard_of_care) {
    const soc = data.standard_of_care;
    lines.push("# Standard of Care");
    lines.push(csvRow("All Compartments Inspected", soc.all_compartments_inspected));
    if (soc.all_compartments_inspected_justification) lines.push(csvRow("", soc.all_compartments_inspected_justification));
    lines.push(csvRow("Diagnostic Before Intervention", soc.diagnostic_before_intervention));
    if (soc.diagnostic_before_intervention_justification) lines.push(csvRow("", soc.diagnostic_before_intervention_justification));
    lines.push(csvRow("All Pathology Addressed", soc.all_pathology_addressed));
    if (soc.all_pathology_addressed_justification) lines.push(csvRow("", soc.all_pathology_addressed_justification));
    lines.push("");
  }

  // Positioning & Perioperative
  if (data.positioning) {
    lines.push("# Positioning");
    if (data.positioning.patient_position) lines.push(csvRow("Patient Position", data.positioning.patient_position));
    if (data.positioning.extremity_setup) lines.push(csvRow("Extremity Setup", data.positioning.extremity_setup));
    if (data.positioning.tourniquet) lines.push(csvRow("Tourniquet", data.positioning.tourniquet));
    lines.push("");
  }
  if (data.perioperative) {
    lines.push("# Perioperative");
    if (data.perioperative.tourniquet_time_estimate) lines.push(csvRow("Tourniquet Time", data.perioperative.tourniquet_time_estimate));
    if (data.perioperative.ebl_estimate) lines.push(csvRow("EBL", data.perioperative.ebl_estimate));
    if (data.perioperative.procedure_start) lines.push(csvRow("Start", data.perioperative.procedure_start));
    if (data.perioperative.procedure_end) lines.push(csvRow("End", data.perioperative.procedure_end));
    lines.push("");
  }

  // Timeline
  if (data.timeline) {
    lines.push("# Procedure Timeline");
    if (data.timeline.procedure_start) lines.push(csvRow("Procedure Start", data.timeline.procedure_start));
    if (data.timeline.cecum_reached) lines.push(csvRow("Cecum Reached", data.timeline.cecum_reached));
    if (data.timeline.withdrawal_start) lines.push(csvRow("Withdrawal Start", data.timeline.withdrawal_start));
    if (data.timeline.procedure_end) lines.push(csvRow("Procedure End", data.timeline.procedure_end));
    if (data.timeline.landmarks?.length) {
      lines.push("Landmark,Timestamp,Phase");
      for (const l of data.timeline.landmarks) lines.push(csvRow(l.name, l.timestamp, l.phase));
    }
    lines.push("");
  }

  // Billing Codes
  lines.push("# Billing Codes");
  lines.push("Type,Code,Description,Justification");
  for (const c of data.cpt_codes ?? []) lines.push(csvRow("CPT", c.code, c.description, c.justification));
  for (const c of data.icd_codes ?? []) lines.push(csvRow("ICD-10", c.code, c.description, c.justification));
  lines.push("");

  // Tier Results
  if (tierResults) {
    const tierNames = [
      { key: "active" as const, label: "Active Thinking (15s)" },
      { key: "deep" as const, label: "Deep Thought (60s)" },
      { key: "short" as const, label: "Short-Term Memory (5min)" },
      { key: "long" as const, label: "Long-Term Memory (15min)" },
    ];
    for (const { key, label } of tierNames) {
      const results = tierResults[key] ?? [];
      if (results.length === 0) continue;
      lines.push(`# ${label}`);
      lines.push("Window_Start,Window_End,Location,Activity,Analysis,Safety_Flags");
      for (const r of results) {
        lines.push(csvRow(
          r.window.start_offset,
          r.window.end_offset,
          r.anatomical_location,
          r.primary_activity,
          r.segment_analysis,
          r.safety_flags?.join("; "),
        ));
      }
      lines.push("");
    }
  }

  return lines.join("\n");
}

// ── XML ──────────────────────────────────────────────────────────────

function findingToXML(f: Finding): string {
  const lines = [
    "    <finding>",
    xmlOptTag("id", f.finding_id ?? f.lesion_id ?? f.id),
    xmlOptTag("location", getLoc(f)),
    xmlOptTag("description", f.description),
    xmlOptTag("classification", f.outerbridge_grade ?? f.paris_classification ?? f.classification),
    xmlOptTag("vessel", f.vessel),
    xmlOptTag("stenosis_percent", f.stenosis_percent),
    xmlOptTag("acc_aha_type", f.acc_aha_type),
    xmlOptTag("timi_flow", f.timi_flow),
    xmlOptTag("calcification", f.calcification),
    xmlOptTag("thrombus_grade", f.thrombus_grade),
    xmlOptTag("morphology", f.morphology),
    xmlOptTag("nice_type", f.nice_type),
    xmlOptTag("jnet_type", f.jnet_type),
    xmlOptTag("size_mm", f.size_mm),
    xmlOptTag("timestamp", f.timestamp),
    xmlOptTag("verified", f.verified),
    "    </finding>",
  ];
  return lines.filter(Boolean).join("\n");
}

function interventionToXML(i: Intervention): string {
  const lines = [
    "    <intervention>",
    xmlOptTag("technique", getTech(i.technique)),
    xmlOptTag("finding_id", i.finding_id ?? i.lesion_id),
    xmlOptTag("device", i.device),
    xmlOptTag("details", i.details),
    xmlOptTag("instruments", i.instruments?.join(", ")),
    xmlOptTag("samples_count", i.samples_count),
    xmlOptTag("bleeding_severity", i.bleeding_severity),
    xmlOptTag("biopsy_type", i.biopsy_type),
    xmlOptTag("clip_count", i.clip_count),
    xmlOptTag("structure", i.structure),
    xmlOptTag("timi_flow_pre", i.timi_flow_pre),
    xmlOptTag("timi_flow_post", i.timi_flow_post),
    xmlOptTag("timestamp_start", i.timestamp_start),
    xmlOptTag("timestamp_end", i.timestamp_end),
    xmlOptTag("verified", i.verified),
    "    </intervention>",
  ];
  return lines.filter(Boolean).join("\n");
}

function toXML(data: FinalAnalysis, tierResults?: TierResultSets): string {
  const parts: string[] = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    "<analysis>",
    `  ${xmlTag("procedure_summary", data.procedure_summary)}`,
  ];

  // Findings
  parts.push("  <findings>", ...data.findings.map(findingToXML), "  </findings>");

  // Interventions
  parts.push("  <interventions>", ...data.interventions.map(interventionToXML), "  </interventions>");

  // Safety Flags
  parts.push("  <safety_flags>");
  for (const s of data.safety_flags) {
    parts.push(`    <safety_flag>\n      ${xmlTag("timestamp", s.timestamp)}\n      ${xmlTag("flag", s.flag)}\n    </safety_flag>`);
  }
  parts.push("  </safety_flags>");

  // Negative Findings
  if ((data.negative_findings ?? []).length > 0) {
    parts.push("  <negative_findings>");
    for (const nf of data.negative_findings!) parts.push(`    ${xmlTag("item", nf)}`);
    parts.push("  </negative_findings>");
  }

  // Major Events
  if ((data.major_events ?? []).length > 0) {
    parts.push("  <major_events>");
    for (const e of data.major_events!) {
      parts.push(`    <event>\n      ${xmlTag("timestamp", e.timestamp)}\n      ${xmlTag("description", e.description)}\n    </event>`);
    }
    parts.push("  </major_events>");
  }

  // Quality Metrics
  if (data.quality_metrics) {
    const qm = data.quality_metrics;
    parts.push("  <quality_metrics>");
    if (qm.bowel_prep) {
      parts.push("    <bowel_prep>");
      parts.push(xmlOptTag("overall", qm.bowel_prep.overall));
      parts.push(xmlOptTag("bbps_total", qm.bowel_prep.total_score));
      parts.push(xmlOptTag("bbps_right", qm.bowel_prep.right_colon));
      parts.push(xmlOptTag("bbps_transverse", qm.bowel_prep.transverse_colon));
      parts.push(xmlOptTag("bbps_left", qm.bowel_prep.left_colon));
      parts.push("    </bowel_prep>");
    }
    if (qm.exam_completeness) {
      parts.push("    <exam_completeness>");
      parts.push(xmlOptTag("cecum_reached", qm.exam_completeness.cecum_reached));
      parts.push(xmlOptTag("terminal_ileum", qm.exam_completeness.terminal_ileum_intubated));
      parts.push(xmlOptTag("retroflexion", qm.exam_completeness.retroflexion_performed));
      if (qm.exam_completeness.landmarks_seen?.length) parts.push(xmlOptTag("landmarks", qm.exam_completeness.landmarks_seen.join(", ")));
      parts.push("    </exam_completeness>");
    }
    parts.push(xmlOptTag("withdrawal_time_seconds", qm.withdrawal_time_seconds));
    parts.push(xmlOptTag("total_polyp_count", qm.total_polyp_count));
    parts.push("  </quality_metrics>");
  }

  // Cath Lab
  if (data.cath_lab_quality) {
    const cl = data.cath_lab_quality;
    parts.push("  <cath_lab_metrics>");
    parts.push(xmlOptTag("fluoroscopy_time", cl.fluoroscopy_time ?? cl.fluoroscopy_time_estimate));
    parts.push(xmlOptTag("contrast", cl.contrast_volume ?? cl.contrast_observations));
    parts.push(xmlOptTag("radiation_dose", cl.radiation_dose ?? cl.radiation_dose_reading));
    parts.push(xmlOptTag("cine_runs", cl.cine_runs_count));
    parts.push("  </cath_lab_metrics>");
  }

  // CVS
  if (data.critical_view_of_safety) {
    const cvs = data.critical_view_of_safety;
    parts.push("  <critical_view_of_safety>");
    parts.push(xmlOptTag("cvs_achieved", cvs.cvs_achieved));
    parts.push(xmlOptTag("calot_triangle_cleared", cvs.calot_triangle_cleared));
    parts.push(xmlOptTag("two_structures_identified", cvs.two_structures_identified));
    parts.push(xmlOptTag("lower_third_separated", cvs.lower_third_separated));
    parts.push(xmlOptTag("doublet_view_documented", cvs.doublet_view_documented));
    parts.push(xmlOptTag("notes", cvs.notes));
    parts.push("  </critical_view_of_safety>");
  }

  if (data.gallbladder_grading) {
    parts.push("  <gallbladder_grading>");
    parts.push(xmlOptTag("parkland_grade", data.gallbladder_grading.parkland_grade));
    parts.push(xmlOptTag("inflammation", data.gallbladder_grading.inflammation_severity));
    parts.push(xmlOptTag("adhesions", data.gallbladder_grading.adhesion_severity));
    parts.push("  </gallbladder_grading>");
  }

  if (data.conversion_to_open) {
    parts.push(xmlOptTag("conversion_to_open", data.conversion_to_open.converted));
    if (data.conversion_to_open.reason) parts.push(xmlOptTag("conversion_reason", data.conversion_to_open.reason));
  }
  if (data.cholangiogram_performed != null) parts.push(xmlOptTag("cholangiogram_performed", data.cholangiogram_performed));

  // Vessel Survey
  if (data.vessel_survey) {
    parts.push("  <vessel_survey>");
    parts.push(xmlOptTag("dominance", data.vessel_survey.dominance));
    if (data.vessel_survey.vessels_interrogated?.length) parts.push(xmlOptTag("vessels", data.vessel_survey.vessels_interrogated.join(", ")));
    parts.push(xmlOptTag("survey_complete", data.vessel_survey.survey_complete));
    if (data.vessel_survey.projections_used?.length) parts.push(xmlOptTag("projections", data.vessel_survey.projections_used.join(", ")));
    parts.push(xmlOptTag("collaterals", data.vessel_survey.collaterals_observed));
    parts.push("  </vessel_survey>");
  }

  // Vascular Access
  if (data.vascular_access) {
    parts.push("  <vascular_access>");
    parts.push(xmlOptTag("access_site", data.vascular_access.access_site));
    parts.push(xmlOptTag("sheath_size", data.vascular_access.sheath_size));
    parts.push(xmlOptTag("guide_catheter", data.vascular_access.guide_catheter));
    if (data.vascular_access.diagnostic_catheters?.length) parts.push(xmlOptTag("diagnostic_catheters", data.vascular_access.diagnostic_catheters.join(", ")));
    parts.push("  </vascular_access>");
  }

  // Compartment Completeness
  if (data.compartment_completeness) {
    parts.push("  <compartment_completeness>");
    for (const [name, val] of Object.entries(data.compartment_completeness)) {
      if (typeof val === "boolean") {
        parts.push(`    <compartment name="${escapeXML(name)}" inspected="${val}" />`);
      } else if (val && typeof val === "object") {
        parts.push(`    <compartment name="${escapeXML(name)}" inspected="${val.inspected}" confidence="${val.confidence}" />`);
      }
    }
    parts.push("  </compartment_completeness>");
  }

  // Standard of Care
  if (data.standard_of_care) {
    const soc = data.standard_of_care;
    parts.push("  <standard_of_care>");
    parts.push(xmlOptTag("all_compartments_inspected", soc.all_compartments_inspected));
    parts.push(xmlOptTag("all_compartments_justification", soc.all_compartments_inspected_justification));
    parts.push(xmlOptTag("diagnostic_before_intervention", soc.diagnostic_before_intervention));
    parts.push(xmlOptTag("diagnostic_justification", soc.diagnostic_before_intervention_justification));
    parts.push(xmlOptTag("all_pathology_addressed", soc.all_pathology_addressed));
    parts.push(xmlOptTag("pathology_justification", soc.all_pathology_addressed_justification));
    parts.push("  </standard_of_care>");
  }

  // Positioning & Perioperative
  if (data.positioning) {
    parts.push("  <positioning>");
    parts.push(xmlOptTag("patient_position", data.positioning.patient_position));
    parts.push(xmlOptTag("extremity_setup", data.positioning.extremity_setup));
    parts.push(xmlOptTag("tourniquet", data.positioning.tourniquet));
    parts.push("  </positioning>");
  }
  if (data.perioperative) {
    parts.push("  <perioperative>");
    parts.push(xmlOptTag("tourniquet_time", data.perioperative.tourniquet_time_estimate));
    parts.push(xmlOptTag("ebl", data.perioperative.ebl_estimate));
    parts.push(xmlOptTag("procedure_start", data.perioperative.procedure_start));
    parts.push(xmlOptTag("procedure_end", data.perioperative.procedure_end));
    parts.push("  </perioperative>");
  }

  // Timeline
  if (data.timeline) {
    parts.push("  <timeline>");
    parts.push(xmlOptTag("procedure_start", data.timeline.procedure_start));
    parts.push(xmlOptTag("cecum_reached", data.timeline.cecum_reached));
    parts.push(xmlOptTag("withdrawal_start", data.timeline.withdrawal_start));
    parts.push(xmlOptTag("procedure_end", data.timeline.procedure_end));
    if (data.timeline.landmarks?.length) {
      parts.push("    <landmarks>");
      for (const l of data.timeline.landmarks) {
        parts.push(`      <landmark>\n        ${xmlTag("name", l.name)}\n        ${xmlTag("timestamp", l.timestamp)}\n        ${xmlTag("phase", l.phase ?? "")}\n      </landmark>`);
      }
      parts.push("    </landmarks>");
    }
    parts.push("  </timeline>");
  }

  // Billing Codes
  parts.push("  <billing_codes>");
  parts.push("    <cpt_codes>");
  for (const c of data.cpt_codes ?? []) {
    parts.push(`      <code>\n        ${xmlTag("value", c.code)}\n        ${xmlTag("description", c.description ?? "")}\n        ${xmlTag("justification", c.justification)}\n      </code>`);
  }
  parts.push("    </cpt_codes>");
  parts.push("    <icd_codes>");
  for (const c of data.icd_codes ?? []) {
    parts.push(`      <code>\n        ${xmlTag("value", c.code)}\n        ${xmlTag("description", c.description ?? "")}\n        ${xmlTag("justification", c.justification)}\n      </code>`);
  }
  parts.push("    </icd_codes>");
  parts.push("  </billing_codes>");

  // Tier Results
  if (tierResults) {
    parts.push("  <tier_results>");
    const tierNames = [
      { key: "active" as const, label: "active_thinking" },
      { key: "deep" as const, label: "deep_thought" },
      { key: "short" as const, label: "short_term" },
      { key: "long" as const, label: "long_term" },
    ];
    for (const { key, label } of tierNames) {
      const results = tierResults[key] ?? [];
      if (results.length === 0) continue;
      parts.push(`    <${label}>`);
      for (const r of results) {
        parts.push([
          "      <result>",
          `        ${xmlTag("window_start", String(r.window.start_offset))}`,
          `        ${xmlTag("window_end", String(r.window.end_offset))}`,
          `        ${xmlTag("location", r.anatomical_location ?? "")}`,
          `        ${xmlTag("activity", r.primary_activity ?? "")}`,
          `        ${xmlTag("analysis", r.segment_analysis ?? "")}`,
          r.safety_flags?.length ? `        ${xmlTag("safety_flags", r.safety_flags.join("; "))}` : null,
          "      </result>",
        ].filter(Boolean).join("\n"));
      }
      parts.push(`    </${label}>`);
    }
    parts.push("  </tier_results>");
  }

  parts.push("</analysis>");
  return parts.filter(Boolean).join("\n");
}

// ── Component ────────────────────────────────────────────────────────

const FORMAT_CONFIG: Record<ExportFormat, { ext: string; label: string }> = {
  pdf: { ext: "pdf", label: "PDF" },
  json: { ext: "json", label: "JSON" },
  csv: { ext: "csv", label: "CSV" },
  xml: { ext: "xml", label: "XML" },
};

interface Props {
  data: FinalAnalysis;
  procedureName?: string;
  tierResults?: TierResultSets;
}

export function ExportButton({ data, procedureName, tierResults }: Props) {
  const [menuOpen, setMenuOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!menuOpen) return;
    function onClickOutside(e: MouseEvent) {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", onClickOutside);
    return () => document.removeEventListener("mousedown", onClickOutside);
  }, [menuOpen]);

  async function handleExport(fmt: ExportFormat) {
    setMenuOpen(false);
    const { ext, label } = FORMAT_CONFIG[fmt];

    if (fmt === "pdf") {
      const filePath = await save({
        title: "Export PDF Report",
        defaultPath: `emma-report.pdf`,
        filters: [{ name: "PDF", extensions: ["pdf"] }],
      });
      if (!filePath) return;
      const bytes = await exportPdf(data, procedureName, tierResults);
      await writeFile(filePath, new Uint8Array(bytes));
      return;
    }

    let content: string;
    if (fmt === "json") content = toJSON(data, tierResults);
    else if (fmt === "csv") content = toCSV(data, tierResults);
    else content = toXML(data, tierResults);

    const filePath = await save({
      title: `Export Report as ${label}`,
      defaultPath: `emma-report.${ext}`,
      filters: [{ name: label, extensions: [ext] }],
    });
    if (!filePath) return;
    await writeTextFile(filePath, content);
  }

  return (
    <div className="export-dropdown-wrap" ref={wrapRef}>
      <button
        className="export-btn"
        onClick={() => setMenuOpen((o) => !o)}
        title="Export report"
      >
        <Download size={14} />
      </button>
      {menuOpen && (
        <div className="export-menu">
          {(["pdf", "json", "csv", "xml"] as ExportFormat[]).map((fmt) => (
            <button
              key={fmt}
              className="export-menu-item"
              onClick={() => handleExport(fmt)}
            >
              {FORMAT_CONFIG[fmt].label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
