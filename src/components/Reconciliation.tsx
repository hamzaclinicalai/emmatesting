import { CheckCircle } from "lucide-react";
import type { Reconciliation as ReconciliationType } from "../types";

interface Props {
  reconciliation: ReconciliationType;
}

export function Reconciliation({ reconciliation }: Props) {
  return (
    <div className="panel-section">
      <h2><CheckCircle size={14} />Verification</h2>
      <div className="panel-section-body reconciliation-stats">
        <div className="recon-stat verified">
          <span className="recon-value">{reconciliation.verified_findings}</span>
          <span className="recon-label">Verified</span>
        </div>
        <div className="recon-stat missed">
          <span className="recon-value">{reconciliation.missed_findings}</span>
          <span className="recon-label">Missed</span>
        </div>
        <div className="recon-stat rejected">
          <span className="recon-value">{reconciliation.rejections.length}</span>
          <span className="recon-label">Rejected</span>
        </div>
        <div className="recon-stat interventions">
          <span className="recon-value">{reconciliation.verified_interventions}</span>
          <span className="recon-label">Interventions</span>
        </div>
      </div>
    </div>
  );
}
