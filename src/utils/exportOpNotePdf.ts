import type { OpNoteFields } from "../components/OpNoteModal";
import logoDataUrl from "../assets/logo-emma.png";

async function loadJsPdf() {
  const { default: jsPDF } = await import("jspdf");
  return jsPDF;
}

type jsPDF = import("jspdf").jsPDF;

const DARK = { r: 30, g: 30, b: 30 };
const MID = { r: 110, g: 110, b: 110 };
const RED = { r: 180, g: 40, b: 40 };

const PAGE_W = 210;
const MARGIN = 18;
const CONTENT_W = PAGE_W - MARGIN * 2;

function ensureY(doc: jsPDF, y: number, need: number): number {
  if (y + need > doc.internal.pageSize.height - 20) {
    doc.addPage();
    return MARGIN + 5;
  }
  return y;
}

function heading(doc: jsPDF, y: number, title: string): number {
  y = ensureY(doc, y, 12);
  doc.setFontSize(9);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  doc.text(title.toUpperCase(), MARGIN, y);
  return y + 5.5;
}

function body(doc: jsPDF, y: number, text: string): number {
  doc.setFontSize(9);
  doc.setFont("helvetica", "normal");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  const lines = doc.splitTextToSize(text, CONTENT_W);
  for (const line of lines) {
    y = ensureY(doc, y, 5);
    doc.text(line, MARGIN, y);
    y += 4.5;
  }
  return y + 3;
}

function kvRow(doc: jsPDF, y: number, label: string, value: string): number {
  y = ensureY(doc, y, 8);
  doc.setFontSize(9);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  doc.text(label.toUpperCase(), MARGIN, y);
  doc.setFont("helvetica", "normal");
  const labelW = 55;
  const valLines = doc.splitTextToSize(value || "[Not documented]", CONTENT_W - labelW);
  for (let i = 0; i < valLines.length; i++) {
    if (i > 0) y = ensureY(doc, y + 4.5, 5);
    doc.text(valLines[i], MARGIN + labelW, y);
  }
  return y + 6;
}

function addFooter(doc: jsPDF) {
  const pageCount = doc.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    const y = doc.internal.pageSize.height - 10;
    doc.setFontSize(7);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(MID.r, MID.g, MID.b);
    doc.text("CONFIDENTIAL", MARGIN, y);
    doc.setFont("helvetica", "normal");
    doc.text(
      "AI-Generated — Must be reviewed and signed by the attending surgeon",
      PAGE_W / 2, y, { align: "center" },
    );
    doc.text(`${i} / ${pageCount}`, PAGE_W - MARGIN, y, { align: "right" });
  }
}

export async function exportOpNotePdf(f: OpNoteFields): Promise<Uint8Array> {
  const jsPDF = await loadJsPdf();
  const doc = new jsPDF({ unit: "mm", format: "a4" });
  let y = MARGIN;

  // ── Header ────────────────────────────────────────────────────────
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
  doc.text("AI-Generated Operative Note", MARGIN + 32, y + 1);

  doc.setFontSize(6.5);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(RED.r, RED.g, RED.b);
  doc.text("DRAFT — MUST BE VERIFIED", PAGE_W - MARGIN, y + 1, { align: "right" });

  y += 10;
  doc.setDrawColor(200, 200, 200);
  doc.setLineWidth(0.3);
  doc.line(MARGIN, y, PAGE_W - MARGIN, y);
  y += 8;

  // ── Title ─────────────────────────────────────────────────────────
  doc.setFontSize(12);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  doc.text("OPERATIVE NOTE", PAGE_W / 2, y, { align: "center" });
  y += 10;

  // ── Header fields ─────────────────────────────────────────────────
  y = kvRow(doc, y, "Date of Procedure", f.dateOfProcedure);
  y = kvRow(doc, y, "Surgeon", f.surgeon || "[Attending Surgeon Name]");
  y = kvRow(doc, y, "Assistant", f.assistant || "[Assistant Name]");
  y = kvRow(doc, y, "Anesthesia", f.anesthesia || "[Not documented]");
  y += 2;

  y = kvRow(doc, y, "Preop Diagnosis", f.preopDiagnosis || "[To be completed]");
  y = kvRow(doc, y, "Postop Diagnosis", f.postopDiagnosis || "[To be completed]");
  y = kvRow(doc, y, "Procedure Performed", f.procedurePerformed || "[To be completed]");
  y += 2;

  // ── Narrative sections ────────────────────────────────────────────
  y = heading(doc, y, "Description of Procedure");
  y = body(doc, y, f.description);

  y = heading(doc, y, "Findings");
  y = body(doc, y, f.findings);

  y = heading(doc, y, "Complications");
  y = body(doc, y, f.complications);

  // ── Short fields ──────────────────────────────────────────────────
  y = kvRow(doc, y, "Estimated Blood Loss", f.ebl || "[Not captured on video]");
  y = kvRow(doc, y, "Specimens", f.specimens || "None");
  y = kvRow(doc, y, "Drains", f.drains || "None documented");
  y = kvRow(doc, y, "Disposition", f.disposition || "[To be completed by attending]");
  y += 2;

  // ── Instruments ───────────────────────────────────────────────────
  if (f.instruments) {
    y = heading(doc, y, "Instruments");
    y = body(doc, y, f.instruments);
  }

  // ── Billing Codes ─────────────────────────────────────────────────
  if (f.billingCodes) {
    y = heading(doc, y, "Suggested Billing Codes");
    y = body(doc, y, f.billingCodes);
  }

  // ── Signature block ───────────────────────────────────────────────
  y += 10;
  y = ensureY(doc, y, 20);
  doc.setDrawColor(DARK.r, DARK.g, DARK.b);
  doc.setLineWidth(0.4);
  doc.line(MARGIN, y, 100, y);
  y += 4;
  doc.setFontSize(9);
  doc.setFont("helvetica", "normal");
  doc.setTextColor(DARK.r, DARK.g, DARK.b);
  doc.text("Surgeon Signature / Date", MARGIN, y);

  addFooter(doc);

  return doc.output("arraybuffer") as unknown as Uint8Array;
}
