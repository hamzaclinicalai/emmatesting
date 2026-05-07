import { ClipboardCheck, Check, X } from "lucide-react";
import type {
  StandardOfCare as StandardOfCareType,
  Positioning,
  Perioperative,
} from "../types";

interface Props {
  standardOfCare?: StandardOfCareType;
  positioning?: Positioning;
  perioperative?: Perioperative;
}

interface Criterion {
  label: string;
  met: boolean;
  justification?: string;
}

export function StandardOfCare({ standardOfCare, positioning, perioperative }: Props) {
  const hasSOC = standardOfCare && (
    standardOfCare.all_compartments_inspected != null ||
    standardOfCare.diagnostic_before_intervention != null ||
    standardOfCare.all_pathology_addressed != null
  );
  const hasPos = positioning && (positioning.patient_position || positioning.extremity_setup || positioning.tourniquet);
  const hasPeri = perioperative && (
    perioperative.tourniquet_time_estimate || perioperative.ebl_estimate ||
    perioperative.procedure_start || perioperative.procedure_end
  );

  if (!hasSOC && !hasPos && !hasPeri) return null;

  const criteria: Criterion[] = [];
  if (standardOfCare) {
    if (standardOfCare.all_compartments_inspected != null) {
      criteria.push({
        label: "All compartments inspected",
        met: standardOfCare.all_compartments_inspected,
        justification: standardOfCare.all_compartments_inspected_justification,
      });
    }
    if (standardOfCare.diagnostic_before_intervention != null) {
      criteria.push({
        label: "Diagnostic before intervention",
        met: standardOfCare.diagnostic_before_intervention,
        justification: standardOfCare.diagnostic_before_intervention_justification,
      });
    }
    if (standardOfCare.all_pathology_addressed != null) {
      criteria.push({
        label: "All pathology addressed",
        met: standardOfCare.all_pathology_addressed,
        justification: standardOfCare.all_pathology_addressed_justification,
      });
    }
  }

  return (
    <div className="panel-section">
      <h2><ClipboardCheck size={14} />Standard of Care</h2>
      <div className="panel-section-body">
        {criteria.length > 0 && (
          <div className="soc-section">
            {criteria.map((c, i) => (
              <div key={i} className={`soc-criterion ${c.met ? "met" : "not-met"}`}>
                <span className="soc-icon">{c.met ? <Check size={12} /> : <X size={12} />}</span>
                <span className="soc-label">{c.label}</span>
                {c.justification && <span className="soc-justification">{c.justification}</span>}
              </div>
            ))}
          </div>
        )}

        {hasPos && (
          <div className="soc-section">
            <div className="soc-sub-label">Positioning</div>
            <div className="soc-kv-grid">
              {positioning!.patient_position && (
                <div className="soc-kv">
                  <span className="soc-kv-label">Patient Position</span>
                  <span className="soc-kv-value">{positioning!.patient_position}</span>
                </div>
              )}
              {positioning!.extremity_setup && (
                <div className="soc-kv">
                  <span className="soc-kv-label">Extremity Setup</span>
                  <span className="soc-kv-value">{positioning!.extremity_setup}</span>
                </div>
              )}
              {positioning!.tourniquet && (
                <div className="soc-kv">
                  <span className="soc-kv-label">Tourniquet</span>
                  <span className="soc-kv-value">{positioning!.tourniquet}</span>
                </div>
              )}
            </div>
          </div>
        )}

        {hasPeri && (
          <div className="soc-section">
            <div className="soc-sub-label">Perioperative</div>
            <div className="soc-kv-grid">
              {perioperative!.tourniquet_time_estimate && (
                <div className="soc-kv">
                  <span className="soc-kv-label">Tourniquet Time</span>
                  <span className="soc-kv-value">{perioperative!.tourniquet_time_estimate}</span>
                </div>
              )}
              {perioperative!.ebl_estimate && (
                <div className="soc-kv">
                  <span className="soc-kv-label">EBL Estimate</span>
                  <span className="soc-kv-value">{perioperative!.ebl_estimate}</span>
                </div>
              )}
              {perioperative!.procedure_start && (
                <div className="soc-kv">
                  <span className="soc-kv-label">Procedure Start</span>
                  <span className="soc-kv-value">{perioperative!.procedure_start}</span>
                </div>
              )}
              {perioperative!.procedure_end && (
                <div className="soc-kv">
                  <span className="soc-kv-label">Procedure End</span>
                  <span className="soc-kv-value">{perioperative!.procedure_end}</span>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
