import { Monitor } from "lucide-react";
import type { Equipment } from "../types";

interface Props {
  equipment: Equipment;
}

export function EquipmentInfo({ equipment }: Props) {
  const scope = equipment.scope;
  const analytics = equipment.imaging_analytics;
  const modes = equipment.imaging_modes_used ?? analytics?.modes_used ?? [];
  const features = equipment.features_observed ?? [];

  const hasContent = scope?.model || scope?.serial || modes.length > 0 || features.length > 0 || analytics;
  if (!hasContent) return null;

  return (
    <div className="panel-section panel-section--muted">
      <h2><Monitor size={14} />Equipment</h2>
      <div className="panel-section-body equipment-info">
        {scope?.model && (
          <div className="equipment-row">
            <span className="equipment-label">Scope Model</span>
            <span className="equipment-value">{scope.model}</span>
          </div>
        )}
        {scope?.serial && (
          <div className="equipment-row">
            <span className="equipment-label">Serial</span>
            <span className="equipment-value">{scope.serial}</span>
          </div>
        )}

        {modes.length > 0 && (
          <div className="equipment-row">
            <span className="equipment-label">Imaging Modes</span>
            <div className="equipment-tags">
              {modes.map((m, i) => (
                <span key={i} className="imaging-mode-tag">{m}</span>
              ))}
            </div>
          </div>
        )}

        {analytics?.nbi_utilization_percent != null && (
          <div className="equipment-row">
            <span className="equipment-label">NBI Utilization</span>
            <span className="equipment-value">{analytics.nbi_utilization_percent}%</span>
          </div>
        )}

        {analytics?.mode_switches != null && (
          <div className="equipment-row">
            <span className="equipment-label">Mode Switches</span>
            <span className="equipment-value">{analytics.mode_switches}</span>
          </div>
        )}

        {features.length > 0 && (
          <div className="equipment-row">
            <span className="equipment-label">Features</span>
            <div className="equipment-tags">
              {features.map((f, i) => (
                <span key={i} className="imaging-mode-tag">{f}</span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
