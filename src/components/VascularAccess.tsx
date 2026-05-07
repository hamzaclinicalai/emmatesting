import { CircleDot } from "lucide-react";
import type { VascularAccess as VascularAccessType } from "../types";

interface Props {
  access: VascularAccessType;
}

export function VascularAccess({ access }: Props) {
  const hasData = access.access_site || access.sheath_size || access.guide_catheter;
  if (!hasData) return null;

  return (
    <div className="panel-section">
      <h2><CircleDot size={14} />Vascular Access</h2>
      <div className="panel-section-body">
        {access.access_site && (
          <div className="kv-row">
            <span className="kv-label">Access site</span>
            <span className="kv-value">{access.access_site.replace(/_/g, " ")}</span>
          </div>
        )}
        {access.sheath_size && (
          <div className="kv-row">
            <span className="kv-label">Sheath</span>
            <span className="kv-value">{access.sheath_size}</span>
          </div>
        )}
        {access.guide_catheter && (
          <div className="kv-row">
            <span className="kv-label">Guide catheter</span>
            <span className="kv-value">{access.guide_catheter}</span>
          </div>
        )}
        {(access.diagnostic_catheters ?? []).length > 0 && (
          <div className="kv-row">
            <span className="kv-label">Diagnostic catheters</span>
            <span className="kv-value">{access.diagnostic_catheters!.join(", ")}</span>
          </div>
        )}
      </div>
    </div>
  );
}
