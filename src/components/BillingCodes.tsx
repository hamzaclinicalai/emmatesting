import { FileText } from "lucide-react";
import type { BillingCode } from "../types";

interface Props {
  cptCodes: BillingCode[];
  icdCodes: BillingCode[];
}

function CodeRow({ code, description, justification, variant }: BillingCode & { variant: "cpt" | "icd" }) {
  return (
    <div className="code-row">
      <span className={`code-badge ${variant}`}>{code}</span>
      <div className="code-detail">
        {description && <span className="code-description">{description}</span>}
        <span className="code-justification">{justification}</span>
      </div>
    </div>
  );
}

export function BillingCodes({ cptCodes, icdCodes }: Props) {
  if (cptCodes.length === 0 && icdCodes.length === 0) return null;

  return (
    <div className="panel-section">
      <h2><FileText size={14} />Suggested Billing Codes</h2>
      <div className="panel-section-body billing-codes-list">
        {cptCodes.length > 0 && (
          <div className="code-section">
            <div className="code-section-label">CPT</div>
            {cptCodes.map((c, i) => (
              <CodeRow key={i} {...c} variant="cpt" />
            ))}
          </div>
        )}
        {icdCodes.length > 0 && (
          <div className="code-section">
            <div className="code-section-label">ICD-10</div>
            {icdCodes.map((c, i) => (
              <CodeRow key={i} {...c} variant="icd" />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
