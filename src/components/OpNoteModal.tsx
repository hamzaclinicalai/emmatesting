import { useState, useRef, useEffect, useCallback } from "react";
import { X, Download, FileText, Pencil, Check } from "lucide-react";
import { save } from "@tauri-apps/plugin-dialog";
import { writeFile } from "@tauri-apps/plugin-fs";
import type { FinalAnalysis, BillingCode } from "../types";
import "./OpNoteModal.css";

interface Props {
  data: FinalAnalysis;
  procedureName?: string;
  onClose: () => void;
}

/** Every piece of text in the op note lives here so edits are uniform. */
export interface OpNoteFields {
  dateOfProcedure: string;
  surgeon: string;
  assistant: string;
  anesthesia: string;
  preopDiagnosis: string;
  postopDiagnosis: string;
  procedurePerformed: string;
  description: string;
  findings: string;
  complications: string;
  ebl: string;
  specimens: string;
  drains: string;
  disposition: string;
  instruments: string;
  billingCodes: string;
}

// ── Builders ────────────────────────────────────────────────────────

function getLocation(f: { location?: string | { segment?: string }; vessel?: string }): string {
  if (f.vessel) return f.vessel.replace(/_/g, " ");
  if (!f.location) return "";
  return typeof f.location === "string" ? f.location : f.location.segment ?? "";
}

function getTechnique(t?: string | { type?: string }): string {
  if (!t) return "";
  return typeof t === "string" ? t : t.type ?? "";
}

function buildFindings(fa: FinalAnalysis): string {
  if (fa.findings.length === 0) return "No significant findings documented.";
  return fa.findings
    .map((f) => {
      const loc = getLocation(f);
      const desc = f.description || f.morphology || "";
      return loc ? `${loc}: ${desc}` : desc;
    })
    .filter(Boolean)
    .join(". ") + ".";
}

function buildDescription(fa: FinalAnalysis): string {
  const parts: string[] = [];
  parts.push(fa.procedure_summary);
  if (fa.interventions.length > 0) {
    const descs = fa.interventions.map((i) => {
      const tech = getTechnique(i.technique);
      const details = i.details || "";
      const device = i.device ? ` using ${i.device}` : "";
      return `${tech}${device}${details ? `: ${details}` : ""}`;
    }).filter(Boolean);
    if (descs.length > 0) {
      parts.push("Interventions: " + descs.join(". ") + ".");
    }
  }
  return parts.join("\n\n") || "See analysis report for full details.";
}

function buildComplications(fa: FinalAnalysis): string {
  const items: string[] = [];
  for (const sf of fa.safety_flags) items.push(sf.flag);
  for (const me of fa.major_events ?? []) {
    if (!items.some((i) => i.includes(me.description))) items.push(me.description);
  }
  if (items.length === 0) return "None documented.";
  return items.map((item, i) => `${i + 1}. ${item}`).join("\n");
}

function buildDiagnosis(fa: FinalAnalysis): string {
  const codes = fa.icd_codes ?? [];
  if (codes.length > 0) return codes.map((c) => `${c.description || ""} (${c.code})`).join("; ");
  return "";
}

function buildProcedurePerformed(fa: FinalAnalysis, procedureName?: string): string {
  const cpt = fa.cpt_codes ?? [];
  if (cpt.length > 0) return cpt.map((c) => c.description || c.code).join("; ");
  return procedureName || "";
}

function formatCode(prefix: string, c: BillingCode): string {
  const desc = c.description ? ` — ${c.description}` : "";
  return `${prefix} ${c.code}${desc}\n  ${c.justification}`;
}

function buildBillingCodes(fa: FinalAnalysis): string {
  const lines: string[] = [];
  for (const c of fa.cpt_codes ?? []) lines.push(formatCode("CPT", c));
  for (const c of fa.icd_codes ?? []) lines.push(formatCode("ICD-10", c));
  return lines.join("\n\n");
}

function initFields(data: FinalAnalysis, procedureName?: string): OpNoteFields {
  return {
    dateOfProcedure: new Date().toLocaleDateString("en-US", {
      year: "numeric", month: "long", day: "numeric",
    }),
    surgeon: "",
    assistant: "",
    anesthesia: "General",
    preopDiagnosis: buildDiagnosis(data),
    postopDiagnosis: buildDiagnosis(data),
    procedurePerformed: buildProcedurePerformed(data, procedureName),
    description: buildDescription(data),
    findings: buildFindings(data),
    complications: buildComplications(data),
    ebl: data.perioperative?.ebl_estimate || "",
    specimens: "",
    drains: "",
    disposition: "",
    instruments: (data.instruments_detected ?? []).join(", "),
    billingCodes: buildBillingCodes(data),
  };
}

// ── Component ───────────────────────────────────────────────────────

export function OpNoteModal({ data, procedureName, onClose }: Props) {
  const overlayRef = useRef<HTMLDivElement>(null);
  const [exporting, setExporting] = useState(false);
  const [editing, setEditing] = useState(false);
  const [fields, setFields] = useState<OpNoteFields>(() => initFields(data, procedureName));

  const update = useCallback(
    (key: keyof OpNoteFields, value: string) => {
      setFields((prev) => ({ ...prev, [key]: value }));
    },
    [],
  );

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") onClose();
    }
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);

  function handleOverlayClick(e: React.MouseEvent) {
    if (e.target === overlayRef.current) onClose();
  }

  async function handleDownloadPdf() {
    setExporting(true);
    try {
      const { exportOpNotePdf } = await import("../utils/exportOpNotePdf");
      const bytes = await exportOpNotePdf(fields);
      const filePath = await save({
        title: "Save Operative Note",
        defaultPath: "operative-note.pdf",
        filters: [{ name: "PDF", extensions: ["pdf"] }],
      });
      if (filePath) {
        await writeFile(filePath, new Uint8Array(bytes));
      }
    } finally {
      setExporting(false);
    }
  }

  return (
    <div className="opnote-overlay" ref={overlayRef} onClick={handleOverlayClick}>
      <div className="opnote-modal">
        {/* Modal header */}
        <div className="opnote-modal-header">
          <div className="opnote-modal-header-left">
            <FileText size={16} />
            <span>Operative Note</span>
          </div>
          <div className="opnote-modal-header-right">
            <button
              className={`opnote-edit-btn${editing ? " opnote-edit-btn--active" : ""}`}
              onClick={() => setEditing((v) => !v)}
            >
              {editing ? <Check size={14} /> : <Pencil size={14} />}
              {editing ? "Done" : "Edit"}
            </button>
            <button
              className="opnote-download-btn"
              onClick={handleDownloadPdf}
              disabled={exporting}
            >
              <Download size={14} />
              {exporting ? "Exporting..." : "Download PDF"}
            </button>
            <button className="opnote-close-btn" onClick={onClose}>
              <X size={16} />
            </button>
          </div>
        </div>

        {/* Document body */}
        <div className="opnote-body">
          <div className="opnote-document">
            <div className="opnote-draft-banner">
              DRAFT — AI GENERATED — MUST BE VERIFIED BY ATTENDING SURGEON
            </div>

            <h1 className="opnote-title">OPERATIVE NOTE</h1>

            {/* Header fields */}
            <div className="opnote-fields-grid">
              <FieldRow editing={editing} label="Date of Procedure" value={fields.dateOfProcedure} placeholder="[Date]" onChange={(v) => update("dateOfProcedure", v)} />
              <FieldRow editing={editing} label="Surgeon" value={fields.surgeon} placeholder="[Attending Surgeon Name]" onChange={(v) => update("surgeon", v)} />
              <FieldRow editing={editing} label="Assistant" value={fields.assistant} placeholder="[Assistant Name]" onChange={(v) => update("assistant", v)} />
              <FieldRow editing={editing} label="Anesthesia" value={fields.anesthesia} placeholder="[Anesthesia Type]" onChange={(v) => update("anesthesia", v)} />
            </div>

            <div className="opnote-divider" />

            <div className="opnote-fields-grid">
              <FieldRow editing={editing} label="Preoperative Diagnosis" value={fields.preopDiagnosis} placeholder="[Diagnosis]" onChange={(v) => update("preopDiagnosis", v)} />
              <FieldRow editing={editing} label="Postoperative Diagnosis" value={fields.postopDiagnosis} placeholder="[Diagnosis]" onChange={(v) => update("postopDiagnosis", v)} />
              <FieldRow editing={editing} label="Procedure Performed" value={fields.procedurePerformed} placeholder="[Procedure]" onChange={(v) => update("procedurePerformed", v)} />
            </div>

            <div className="opnote-divider" />

            <Section editing={editing} title="Description of Procedure" value={fields.description} onChange={(v) => update("description", v)} />
            <Section editing={editing} title="Findings" value={fields.findings} onChange={(v) => update("findings", v)} />
            <Section editing={editing} title="Complications" value={fields.complications} onChange={(v) => update("complications", v)} />

            <div className="opnote-divider" />

            <div className="opnote-fields-grid">
              <FieldRow editing={editing} label="Estimated Blood Loss" value={fields.ebl} placeholder="[Not captured on video]" onChange={(v) => update("ebl", v)} />
              <FieldRow editing={editing} label="Specimens" value={fields.specimens} placeholder="None" onChange={(v) => update("specimens", v)} />
              <FieldRow editing={editing} label="Drains" value={fields.drains} placeholder="None documented" onChange={(v) => update("drains", v)} />
              <FieldRow editing={editing} label="Disposition" value={fields.disposition} placeholder="[To be completed by attending]" onChange={(v) => update("disposition", v)} />
            </div>

            {fields.instruments && (
              <>
                <div className="opnote-divider" />
                <Section editing={editing} title="Instruments" value={fields.instruments} onChange={(v) => update("instruments", v)} />
              </>
            )}

            {fields.billingCodes && (
              <>
                <div className="opnote-divider" />
                <Section editing={editing} title="Suggested Billing Codes" value={fields.billingCodes} onChange={(v) => update("billingCodes", v)} />
              </>
            )}

            {/* Signature block */}
            <div className="opnote-signature">
              <div className="opnote-signature-line" />
              <span>Surgeon Signature / Date</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// ── Sub-components ──────────────────────────────────────────────────

function FieldRow({
  editing,
  label,
  value,
  placeholder,
  onChange,
}: {
  editing: boolean;
  label: string;
  value: string;
  placeholder?: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="opnote-field-row">
      <span className="opnote-field-label">{label.toUpperCase()}</span>
      {editing ? (
        <input
          className="opnote-field-input"
          type="text"
          value={value}
          placeholder={placeholder}
          onChange={(e) => onChange(e.target.value)}
        />
      ) : (
        <span className={`opnote-field-value${!value && placeholder ? " opnote-field-value--placeholder" : ""}`}>
          {value || placeholder}
        </span>
      )}
    </div>
  );
}

function Section({
  editing,
  title,
  value,
  onChange,
}: {
  editing: boolean;
  title: string;
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="opnote-section">
      <h3 className="opnote-section-title">{title.toUpperCase()}</h3>
      {editing ? (
        <textarea
          className="opnote-section-textarea"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          rows={Math.max(3, value.split("\n").length + 1)}
        />
      ) : (
        <p className="opnote-section-body">{value}</p>
      )}
    </div>
  );
}
