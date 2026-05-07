import type { FinalAnalysis, Finding, TierResult } from "../types";
import logoDataUrl from "../assets/logo-emma.png";

// Lazy-loaded to keep main bundle small
async function loadJsPdf() {
  const [{ default: jsPDF }, { default: autoTable }] = await Promise.all([
    import("jspdf"),
    import("jspdf-autotable"),
  ]);
  return { jsPDF, autoTable };
}

type jsPDF = import("jspdf").jsPDF;

// Colors — clinical, subdued palette
const DARK = { r: 30, g: 30, b: 30 };
const MID = { r: 110, g: 110, b: 110 };
const HEADER_BG = { r: 60, g: 60, b: 60 };   // dark gray for table headers
const LIGHT_BG = { r: 248, g: 248, b: 248 };
const RED = { r: 180, g: 40, b: 40 };         // muted red for safety only

const PAGE_W = 210; // A4 mm
const MARGIN = 18;
const CONTENT_W = PAGE_W - MARGIN * 2;

function getTechnique(t?: string | { type?: string }): string {
  if (!t) return "—";
  if (typeof t === "string") return t;
  return t.type || "—";
}

function getLocation(f: Finding): string {
  if (f.vessel) return f.vessel.replace(/_/g, " ");
  if (!f.location) return "—";
  if (typeof f.location === "string") return f.location;
  return f.location.segment || "—";
}

function addFooter(doc: jsPDF) {
  const pageCount = doc.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    const y = doc.internal.pageSize.height - 10;
    doc.setFontSize(7);
    doc.setTextColor(MID.r, MID.g, MID.b);
    doc.text(
      "AI-Generated Report — Must be reviewed by a qualified healthcare professional before clinical use",
      PAGE_W / 2,
      y,
      { align: "center" }
    );
    doc.text(`${i} / ${pageCount}`, PAGE_W - MARGIN, y, { align: "right" });
  }
}

function sectionHeader(doc: jsPDF, y: number, title: string): number {
  if (y > doc.internal.pageSize.height - 40) {
    doc.addPage();
    y = MARGIN + 5;
  }
  doc.setFontSize(10);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  doc.text(title.toUpperCase(), MARGIN, y);
  y += 1.5;
  doc.setDrawColor(180, 180, 180);
  doc.setLineWidth(0.3);
  doc.line(MARGIN, y, MARGIN + CONTENT_W, y);
  return y + 4;
}

function bodyText(doc: jsPDF, y: number, text: string, maxWidth?: number): number {
  doc.setFontSize(9);
  doc.setFont("helvetica", "normal");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  const lines = doc.splitTextToSize(text, maxWidth ?? CONTENT_W);
  const lineHeight = 4;
  for (const line of lines) {
    if (y > doc.internal.pageSize.height - 20) {
      doc.addPage();
      y = MARGIN + 5;
    }
    doc.text(line, MARGIN, y);
    y += lineHeight;
  }
  return y + 2;
}

function kvRow(doc: jsPDF, y: number, label: string, value: string): number {
  if (y > doc.internal.pageSize.height - 20) {
    doc.addPage();
    y = MARGIN + 5;
  }
  doc.setFontSize(8.5);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(MID.r, MID.g, MID.b);
  doc.text(label, MARGIN + 2, y);
  doc.setFont("helvetica", "normal");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  doc.text(value, MARGIN + 45, y);
  return y + 4.5;
}

export interface TierResultSets {
  active?: TierResult[];
  deep?: TierResult[];
  short?: TierResult[];
  long?: TierResult[];
}

function formatWindowTime(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export async function exportPdf(fa: FinalAnalysis, procedureName?: string, tierResults?: TierResultSets): Promise<Uint8Array> {
  const { jsPDF, autoTable } = await loadJsPdf();
  const doc = new jsPDF({ unit: "mm", format: "a4" });
  let y = MARGIN;

  // ── Header with logo ──────────────────────────────────────────────
  // Logo is 374x92px → aspect ratio ~4:1
  try {
    doc.addImage(logoDataUrl, "PNG", MARGIN, y - 2, 28, 7);
  } catch {
    doc.setFontSize(14);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(DARK.r, DARK.g, DARK.b);
    doc.text("EMMA", MARGIN, y + 3);
  }

  doc.setFontSize(9);
  doc.setFont("helvetica", "normal");
  doc.setTextColor(MID.r, MID.g, MID.b);
  doc.text("Surgical Video Analysis Report", MARGIN + 32, y);
  doc.setFontSize(7.5);
  const dateLine = new Date().toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
  const metaLine = procedureName ? `${procedureName}  |  ${dateLine}` : dateLine;
  doc.text(metaLine, MARGIN + 32, y + 4);

  // Right-aligned disclaimer — text only, no colored badge
  doc.setFontSize(6.5);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(RED.r, RED.g, RED.b);
  doc.text("AI GENERATED — MUST BE VERIFIED", PAGE_W - MARGIN, y + 1, { align: "right" });

  y += 12;
  doc.setDrawColor(200, 200, 200);
  doc.setLineWidth(0.3);
  doc.line(MARGIN, y, PAGE_W - MARGIN, y);
  y += 5;

  // ── Summary stats — compact inline row ───────────────────────────
  const statParts: string[] = [];
  statParts.push(`${fa.findings.length} finding${fa.findings.length !== 1 ? "s" : ""}`);
  statParts.push(`${fa.interventions.length} intervention${fa.interventions.length !== 1 ? "s" : ""}`);
  if (fa.safety_flags.length > 0) statParts.push(`${fa.safety_flags.length} safety flag${fa.safety_flags.length !== 1 ? "s" : ""}`);
  if (fa.quality_metrics?.bowel_prep?.total_score != null) statParts.push(`BBPS ${fa.quality_metrics.bowel_prep.total_score}/9`);
  if (fa.critical_view_of_safety?.cvs_achieved != null) statParts.push(`CVS: ${fa.critical_view_of_safety.cvs_achieved ? "achieved" : "not achieved"}`);

  doc.setFontSize(8.5);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  doc.text(statParts.join("   |   "), MARGIN, y);
  y += 6;

  // ── Procedure Summary / Narrative ─────────────────────────────────
  y = sectionHeader(doc, y, "Procedure Summary");
  y = bodyText(doc, y, fa.procedure_summary);
  y += 2;

  // ── Safety Flags ──────────────────────────────────────────────────
  if (fa.safety_flags.length > 0) {
    y = sectionHeader(doc, y, "Safety Flags");
    autoTable(doc, {
      startY: y,
      margin: { left: MARGIN, right: MARGIN },
      head: [["Timestamp", "Flag"]],
      body: fa.safety_flags.map((s) => [s.timestamp, s.flag]),
      styles: { fontSize: 8, cellPadding: 2.5 },
      headStyles: { fillColor: [HEADER_BG.r, HEADER_BG.g, HEADER_BG.b], textColor: [255, 255, 255], fontStyle: "bold" },
      alternateRowStyles: { fillColor: [LIGHT_BG.r, LIGHT_BG.g, LIGHT_BG.b] },
      theme: "grid",
    });
    y = (doc as jsPDF & { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 6;
  }

  // ── Findings ──────────────────────────────────────────────────────
  if (fa.findings.length > 0) {
    y = sectionHeader(doc, y, "Findings");

    const hasAngio = fa.findings.some((f) => f.stenosis_percent != null);
    const hasEndo = fa.findings.some((f) => f.nice_type || f.jnet_type || f.size_mm != null);
    const head = hasAngio
      ? [["ID", "Location", "Description", "Stenosis", "TIMI", "Calcification", "Time"]]
      : hasEndo
        ? [["ID", "Location", "Description", "Classification", "Size", "NICE/JNET", "Time"]]
        : [["ID", "Location", "Description", "Classification", "Time"]];

    const body = fa.findings.map((f) => {
      const id = f.finding_id || f.lesion_id || f.id || "";
      const loc = getLocation(f);
      const desc = f.description || f.morphology || "";
      const time = f.timestamp || "";

      if (hasAngio) {
        const stenosis = f.stenosis_percent != null ? `${f.stenosis_percent}%${f.acc_aha_type ? ` ${f.acc_aha_type}` : ""}` : "—";
        const timi = f.timi_flow != null ? String(f.timi_flow) : "—";
        const calc = f.calcification || "—";
        return [id, loc, desc, stenosis, timi, calc, time];
      }
      if (hasEndo) {
        const cls = f.paris_classification || f.classification || "";
        const size = f.size_mm != null ? `${f.size_mm}mm` : f.size || "—";
        const niceJnet = [f.nice_type, f.jnet_type].filter(Boolean).join(" / ") || "—";
        return [id, loc, desc, cls, size, niceJnet, time];
      }
      const cls = f.outerbridge_grade || f.paris_classification || f.classification || "";
      return [id, loc, desc, cls, time];
    });

    autoTable(doc, {
      startY: y,
      margin: { left: MARGIN, right: MARGIN },
      head,
      body,
      styles: { fontSize: 8, cellPadding: 2.5, overflow: "linebreak" },
      headStyles: { fillColor: [HEADER_BG.r, HEADER_BG.g, HEADER_BG.b], textColor: [255, 255, 255], fontStyle: "bold" },
      alternateRowStyles: { fillColor: [LIGHT_BG.r, LIGHT_BG.g, LIGHT_BG.b] },
      columnStyles: { 2: { cellWidth: 60 } },
      theme: "grid",
    });
    y = (doc as jsPDF & { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 6;
  }

  // ── Interventions ─────────────────────────────────────────────────
  if (fa.interventions.length > 0) {
    y = sectionHeader(doc, y, "Interventions");

    const hasTimi = fa.interventions.some((i) => i.timi_flow_pre != null || i.timi_flow_post != null);

    function buildInterventionDetails(intv: typeof fa.interventions[0]): string {
      const parts: string[] = [];
      if (intv.device) parts.push(intv.device);
      if (intv.details) parts.push(intv.details);
      if (intv.samples_count != null) parts.push(`${intv.samples_count} sample${intv.samples_count !== 1 ? "s" : ""}`);
      if (intv.biopsy_type) parts.push(intv.biopsy_type);
      if (intv.bleeding_severity && intv.bleeding_severity !== "none") parts.push(`bleeding: ${intv.bleeding_severity}`);
      if (intv.clip_count != null) parts.push(`${intv.clip_count} clip${intv.clip_count !== 1 ? "s" : ""}`);
      if (intv.structure) parts.push(intv.structure.replace(/_/g, " "));
      return parts.join(" · ") || "—";
    }

    const head = hasTimi
      ? [["Technique", "Finding", "Device / Details", "TIMI", "Time"]]
      : [["Technique", "Finding", "Details", "Instruments", "Time"]];

    const body = fa.interventions.map((intv) => {
      const tech = getTechnique(intv.technique);
      const ref = intv.finding_id || intv.lesion_id || "—";
      const time = [intv.timestamp_start, intv.timestamp_end].filter(Boolean).join(" – ");

      if (hasTimi) {
        const details = buildInterventionDetails(intv);
        const timi = intv.timi_flow_pre != null && intv.timi_flow_post != null
          ? `${intv.timi_flow_pre} → ${intv.timi_flow_post}`
          : "—";
        return [tech, ref, details, timi, time];
      }
      const details = buildInterventionDetails(intv);
      const instruments = intv.instruments?.join(", ") || "—";
      return [tech, ref, details, instruments, time];
    });

    autoTable(doc, {
      startY: y,
      margin: { left: MARGIN, right: MARGIN },
      head,
      body,
      styles: { fontSize: 8, cellPadding: 2.5, overflow: "linebreak" },
      headStyles: { fillColor: [HEADER_BG.r, HEADER_BG.g, HEADER_BG.b], textColor: [255, 255, 255], fontStyle: "bold" },
      alternateRowStyles: { fillColor: [LIGHT_BG.r, LIGHT_BG.g, LIGHT_BG.b] },
      theme: "grid",
    });
    y = (doc as jsPDF & { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 6;
  }

  // ── Negative Findings ─────────────────────────────────────────────
  if ((fa.negative_findings ?? []).length > 0) {
    y = sectionHeader(doc, y, "Negative Findings");
    for (const nf of fa.negative_findings!) {
      if (y > doc.internal.pageSize.height - 20) {
        doc.addPage();
        y = MARGIN + 5;
      }
      doc.setFontSize(8.5);
      doc.setFont("helvetica", "normal");
      doc.setTextColor(DARK.r, DARK.g, DARK.b);
      doc.text(`•  ${nf}`, MARGIN + 2, y);
      y += 4.5;
    }
    y += 2;
  }

  // ── Major Events ─────────────────────────────────────────────────
  if ((fa.major_events ?? []).length > 0) {
    y = sectionHeader(doc, y, "Major Events");
    autoTable(doc, {
      startY: y,
      margin: { left: MARGIN, right: MARGIN },
      head: [["Timestamp", "Event"]],
      body: fa.major_events!.map((e) => [e.timestamp, e.description]),
      styles: { fontSize: 8, cellPadding: 2.5, overflow: "linebreak" },
      headStyles: { fillColor: [HEADER_BG.r, HEADER_BG.g, HEADER_BG.b], textColor: [255, 255, 255], fontStyle: "bold" },
      alternateRowStyles: { fillColor: [LIGHT_BG.r, LIGHT_BG.g, LIGHT_BG.b] },
      theme: "grid",
    });
    y = (doc as jsPDF & { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 6;
  }

  // ── Quality Metrics (endoscopy) ───────────────────────────────────
  if (fa.quality_metrics) {
    const qm = fa.quality_metrics;
    y = sectionHeader(doc, y, "Quality Metrics");
    if (qm.bowel_prep) {
      const bp = qm.bowel_prep;
      if (bp.overall) y = kvRow(doc, y, "Bowel Prep", bp.overall);
      if (bp.total_score != null) y = kvRow(doc, y, "BBPS Total", `${bp.total_score}/9`);
      if (bp.right_colon != null) y = kvRow(doc, y, "BBPS Right", String(bp.right_colon));
      if (bp.transverse_colon != null) y = kvRow(doc, y, "BBPS Transverse", String(bp.transverse_colon));
      if (bp.left_colon != null) y = kvRow(doc, y, "BBPS Left", String(bp.left_colon));
    }
    if (qm.exam_completeness) {
      const ec = qm.exam_completeness;
      if (ec.cecum_reached != null) y = kvRow(doc, y, "Cecum Reached", ec.cecum_reached ? "Yes" : "No");
      if (ec.terminal_ileum_intubated != null) y = kvRow(doc, y, "Terminal Ileum", ec.terminal_ileum_intubated ? "Yes" : "No");
      if (ec.retroflexion_performed != null) y = kvRow(doc, y, "Retroflexion", ec.retroflexion_performed ? "Yes" : "No");
      if (ec.landmarks_seen?.length) y = kvRow(doc, y, "Landmarks", ec.landmarks_seen.join(", "));
    }
    if (qm.withdrawal_time_seconds != null) {
      const mins = Math.floor(qm.withdrawal_time_seconds / 60);
      const secs = qm.withdrawal_time_seconds % 60;
      y = kvRow(doc, y, "Withdrawal Time", `${mins}m ${secs}s`);
    }
    if (qm.total_polyp_count != null) y = kvRow(doc, y, "Total Polyps", String(qm.total_polyp_count));
    y += 2;
  }

  // ── Cath Lab Metrics (angiography) ────────────────────────────────
  if (fa.cath_lab_quality) {
    const cl = fa.cath_lab_quality;
    y = sectionHeader(doc, y, "Cath Lab Metrics");
    const ft = cl.fluoroscopy_time || cl.fluoroscopy_time_estimate;
    if (ft) y = kvRow(doc, y, "Fluoroscopy Time", ft);
    const cv = cl.contrast_volume || cl.contrast_observations;
    if (cv) y = kvRow(doc, y, "Contrast", cv);
    const rd = cl.radiation_dose || cl.radiation_dose_reading;
    if (rd) y = kvRow(doc, y, "Radiation Dose", rd);
    if (cl.cine_runs_count != null) y = kvRow(doc, y, "Cine Runs", String(cl.cine_runs_count));
    y += 2;
  }

  // ── CVS (cholecystectomy) ─────────────────────────────────────────
  if (fa.critical_view_of_safety) {
    const cvs = fa.critical_view_of_safety;
    y = sectionHeader(doc, y, "Critical View of Safety");
    y = kvRow(doc, y, "CVS Achieved", cvs.cvs_achieved ? "Yes" : "No");
    if (cvs.calot_triangle_cleared != null) y = kvRow(doc, y, "Calot Triangle Cleared", cvs.calot_triangle_cleared ? "Yes" : "No");
    if (cvs.two_structures_identified != null) y = kvRow(doc, y, "Two Structures ID'd", cvs.two_structures_identified ? "Yes" : "No");
    if (cvs.lower_third_separated != null) y = kvRow(doc, y, "Lower 1/3 Separated", cvs.lower_third_separated ? "Yes" : "No");
    if (cvs.doublet_view_documented != null) y = kvRow(doc, y, "Doublet View", cvs.doublet_view_documented ? "Yes" : "No");
    if (cvs.notes) y = bodyText(doc, y, cvs.notes);
    y += 2;
  }

  if (fa.conversion_to_open) {
    y = kvRow(doc, y, "Conversion to Open", fa.conversion_to_open.converted ? "Yes" : "No");
    if (fa.conversion_to_open.reason) y = kvRow(doc, y, "Reason", fa.conversion_to_open.reason);
  }
  if (fa.cholangiogram_performed != null) {
    y = kvRow(doc, y, "Cholangiogram", fa.cholangiogram_performed ? "Performed" : "Not performed");
    y += 2;
  }

  if (fa.gallbladder_grading) {
    const gg = fa.gallbladder_grading;
    y = sectionHeader(doc, y, "Gallbladder Grading");
    if (gg.parkland_grade != null) y = kvRow(doc, y, "Parkland Grade", `${gg.parkland_grade}/5`);
    if (gg.inflammation_severity) y = kvRow(doc, y, "Inflammation", gg.inflammation_severity);
    if (gg.adhesion_severity) y = kvRow(doc, y, "Adhesions", gg.adhesion_severity);
    y += 2;
  }

  // ── Vessel Survey (angiography) ───────────────────────────────────
  if (fa.vessel_survey) {
    const vs = fa.vessel_survey;
    y = sectionHeader(doc, y, "Vessel Survey");
    if (vs.dominance) y = kvRow(doc, y, "Dominance", vs.dominance.replace(/_/g, " "));
    if (vs.vessels_interrogated?.length) y = kvRow(doc, y, "Vessels", vs.vessels_interrogated.join(", "));
    if (vs.survey_complete != null) y = kvRow(doc, y, "Survey Complete", vs.survey_complete ? "Yes" : "Incomplete");
    if (vs.projections_used?.length) y = kvRow(doc, y, "Projections", vs.projections_used.join(", "));
    if (vs.collaterals_observed && vs.collaterals_observed.toLowerCase() !== "none") {
      y = kvRow(doc, y, "Collaterals", vs.collaterals_observed);
    }
    y += 2;
  }

  // ── Vascular Access (angiography) ─────────────────────────────────
  if (fa.vascular_access) {
    const va = fa.vascular_access;
    y = sectionHeader(doc, y, "Vascular Access");
    if (va.access_site) y = kvRow(doc, y, "Access Site", va.access_site.replace(/_/g, " "));
    if (va.sheath_size) y = kvRow(doc, y, "Sheath", va.sheath_size);
    if (va.guide_catheter) y = kvRow(doc, y, "Guide Catheter", va.guide_catheter);
    if (va.diagnostic_catheters?.length) y = kvRow(doc, y, "Diagnostic Catheters", va.diagnostic_catheters.join(", "));
    y += 2;
  }

  // ── Compartment Completeness (ortho) ────────────────────────────
  if (fa.compartment_completeness) {
    y = sectionHeader(doc, y, "Compartment Completeness");
    const entries = Object.entries(fa.compartment_completeness);
    for (const [name, val] of entries) {
      const label = name.replace(/_/g, " ");
      if (typeof val === "boolean") {
        y = kvRow(doc, y, label, val ? "Inspected" : "Not inspected");
      } else if (val && typeof val === "object") {
        const status = val.inspected ? "Inspected" : "Not inspected";
        const conf = val.confidence ? ` (${val.confidence})` : "";
        y = kvRow(doc, y, label, `${status}${conf}`);
      }
    }
    y += 2;
  }

  // ── Standard of Care (ortho) ──────────────────────────────────────
  if (fa.standard_of_care) {
    const soc = fa.standard_of_care;
    y = sectionHeader(doc, y, "Standard of Care");
    if (soc.all_compartments_inspected != null) {
      y = kvRow(doc, y, "All Compartments", soc.all_compartments_inspected ? "Yes" : "No");
      if (soc.all_compartments_inspected_justification) y = bodyText(doc, y, soc.all_compartments_inspected_justification);
    }
    if (soc.diagnostic_before_intervention != null) {
      y = kvRow(doc, y, "Diagnostic First", soc.diagnostic_before_intervention ? "Yes" : "No");
      if (soc.diagnostic_before_intervention_justification) y = bodyText(doc, y, soc.diagnostic_before_intervention_justification);
    }
    if (soc.all_pathology_addressed != null) {
      y = kvRow(doc, y, "Pathology Addressed", soc.all_pathology_addressed ? "Yes" : "No");
      if (soc.all_pathology_addressed_justification) y = bodyText(doc, y, soc.all_pathology_addressed_justification);
    }
    y += 2;
  }

  // ── Positioning (ortho) ───────────────────────────────────────────
  if (fa.positioning) {
    const pos = fa.positioning;
    y = sectionHeader(doc, y, "Positioning & Setup");
    if (pos.patient_position) y = kvRow(doc, y, "Patient Position", pos.patient_position);
    if (pos.extremity_setup) y = kvRow(doc, y, "Extremity Setup", pos.extremity_setup);
    if (pos.tourniquet) y = kvRow(doc, y, "Tourniquet", pos.tourniquet);
    y += 2;
  }

  // ── Perioperative (ortho) ─────────────────────────────────────────
  if (fa.perioperative) {
    const peri = fa.perioperative;
    y = sectionHeader(doc, y, "Perioperative Data");
    if (peri.tourniquet_time_estimate) y = kvRow(doc, y, "Tourniquet Time", peri.tourniquet_time_estimate);
    if (peri.ebl_estimate) y = kvRow(doc, y, "Est. Blood Loss", peri.ebl_estimate);
    if (peri.procedure_start) y = kvRow(doc, y, "Procedure Start", peri.procedure_start);
    if (peri.procedure_end) y = kvRow(doc, y, "Procedure End", peri.procedure_end);
    y += 2;
  }

  // ── Procedure Timeline ────────────────────────────────────────────
  if (fa.timeline) {
    const tl = fa.timeline;
    y = sectionHeader(doc, y, "Procedure Timeline");
    if (tl.procedure_start) y = kvRow(doc, y, "Procedure Start", tl.procedure_start);
    if (tl.cecum_reached) y = kvRow(doc, y, "Cecum Reached", tl.cecum_reached);
    if (tl.withdrawal_start) y = kvRow(doc, y, "Withdrawal Start", tl.withdrawal_start);
    if (tl.procedure_end) y = kvRow(doc, y, "Procedure End", tl.procedure_end);
    if (tl.landmarks?.length) {
      y += 1;
      autoTable(doc, {
        startY: y,
        margin: { left: MARGIN, right: MARGIN },
        head: [["Landmark", "Timestamp", "Phase"]],
        body: tl.landmarks.map((l) => [l.name, l.timestamp, l.phase || "—"]),
        styles: { fontSize: 8, cellPadding: 2.5 },
        headStyles: { fillColor: [HEADER_BG.r, HEADER_BG.g, HEADER_BG.b], textColor: [255, 255, 255], fontStyle: "bold" },
        alternateRowStyles: { fillColor: [LIGHT_BG.r, LIGHT_BG.g, LIGHT_BG.b] },
        theme: "grid",
      });
      y = (doc as jsPDF & { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 4;
    }
    y += 2;
  }

  // ── Billing Codes ─────────────────────────────────────────────────
  const hasCpt = fa.cpt_codes?.length > 0;
  const hasIcd = fa.icd_codes?.length > 0;
  if (hasCpt || hasIcd) {
    y = sectionHeader(doc, y, "Suggested Billing Codes");

    const codeRows: string[][] = [];
    for (const c of fa.cpt_codes ?? []) {
      codeRows.push(["CPT", c.code, c.description || "", c.justification]);
    }
    for (const c of fa.icd_codes ?? []) {
      codeRows.push(["ICD-10", c.code, c.description || "", c.justification]);
    }

    autoTable(doc, {
      startY: y,
      margin: { left: MARGIN, right: MARGIN },
      head: [["Type", "Code", "Description", "Justification"]],
      body: codeRows,
      styles: { fontSize: 7.5, cellPadding: 2.5, overflow: "linebreak" },
      headStyles: { fillColor: [HEADER_BG.r, HEADER_BG.g, HEADER_BG.b], textColor: [255, 255, 255], fontStyle: "bold" },
      alternateRowStyles: { fillColor: [LIGHT_BG.r, LIGHT_BG.g, LIGHT_BG.b] },
      columnStyles: { 3: { cellWidth: 55 } },
      theme: "grid",
    });
  }

  // ── Tiered Analysis Results ──────────────────────────────────────
  if (tierResults) {
    const tiers: { label: string; results: TierResult[] }[] = [
      { label: "Active Thinking (15s)", results: tierResults.active ?? [] },
      { label: "Deep Thought (60s)", results: tierResults.deep ?? [] },
      { label: "Short-Term Memory (5min)", results: tierResults.short ?? [] },
      { label: "Long-Term Memory (15min)", results: tierResults.long ?? [] },
    ];

    for (const tier of tiers) {
      if (tier.results.length === 0) continue;

      y = (doc as jsPDF & { lastAutoTable?: { finalY: number } }).lastAutoTable?.finalY
        ? (doc as jsPDF & { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 6
        : y + 4;
      y = sectionHeader(doc, y, `${tier.label} — ${tier.results.length} results`);

      const body = tier.results.map((r) => [
        `${formatWindowTime(r.window.start_offset)} – ${formatWindowTime(r.window.end_offset)}`,
        r.anatomical_location || "—",
        r.primary_activity || "—",
        r.segment_analysis || "—",
      ]);

      autoTable(doc, {
        startY: y,
        margin: { left: MARGIN, right: MARGIN },
        head: [["Window", "Location", "Activity", "Analysis"]],
        body,
        styles: { fontSize: 7, cellPadding: 2, overflow: "linebreak" },
        headStyles: { fillColor: [HEADER_BG.r, HEADER_BG.g, HEADER_BG.b], textColor: [255, 255, 255], fontStyle: "bold" },
        alternateRowStyles: { fillColor: [LIGHT_BG.r, LIGHT_BG.g, LIGHT_BG.b] },
        columnStyles: { 0: { cellWidth: 22 }, 1: { cellWidth: 25 }, 2: { cellWidth: 30 }, 3: { cellWidth: 97 } },
        theme: "grid",
      });
      y = (doc as jsPDF & { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 4;
    }
  }

  // ── Footer on all pages ───────────────────────────────────────────
  addFooter(doc);

  return doc.output("arraybuffer") as unknown as Uint8Array;
}
