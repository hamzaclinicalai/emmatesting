import { Heart } from "lucide-react";
import type { VesselSurvey as VesselSurveyType } from "../types";

interface Props {
  survey: VesselSurveyType;
}

const VESSEL_LABELS: Record<string, string> = {
  left_main: "Left Main",
  lad: "LAD",
  LAD: "LAD",
  lcx: "LCx",
  LCx: "LCx",
  rca: "RCA",
  RCA: "RCA",
  pda: "PDA",
  plv: "PLV",
  diagonal: "Diagonal",
  obtuse_marginal: "Obtuse Marginal",
  ramus: "Ramus Intermedius",
};

function formatVessel(v: string): string {
  return VESSEL_LABELS[v] || v.replace(/_/g, " ");
}

export function VesselSurvey({ survey }: Props) {
  const vessels = survey.vessels_interrogated ?? [];
  if (vessels.length === 0 && !survey.dominance) return null;

  return (
    <div className="panel-section">
      <h2><Heart size={14} />Vessel Survey</h2>
      <div className="panel-section-body">
        {survey.dominance && (
          <div className="kv-row">
            <span className="kv-label">Dominance</span>
            <span className="kv-value">{survey.dominance.replace(/_/g, " ")}</span>
          </div>
        )}
        {vessels.length > 0 && (
          <div className="kv-row">
            <span className="kv-label">Vessels interrogated</span>
            <span className="kv-value">
              <span className="tag-list">
                {vessels.map((v, i) => (
                  <span key={i} className="tag tag--green">{formatVessel(v)}</span>
                ))}
              </span>
            </span>
          </div>
        )}
        {survey.survey_complete != null && (
          <div className="kv-row">
            <span className="kv-label">Survey complete</span>
            <span className="kv-value">{survey.survey_complete ? "Yes" : "Incomplete"}</span>
          </div>
        )}
        {(survey.projections_used ?? []).length > 0 && (
          <div className="kv-row">
            <span className="kv-label">Projections</span>
            <span className="kv-value">
              <span className="tag-list">
                {survey.projections_used!.map((p, i) => (
                  <span key={i} className="tag">{p}</span>
                ))}
              </span>
            </span>
          </div>
        )}
        {survey.collaterals_observed && survey.collaterals_observed.toLowerCase() !== "none" && (
          <div className="kv-row">
            <span className="kv-label">Collaterals</span>
            <span className="kv-value">{survey.collaterals_observed}</span>
          </div>
        )}
      </div>
    </div>
  );
}
