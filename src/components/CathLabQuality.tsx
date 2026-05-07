import { Gauge } from "lucide-react";
import type { CathLabQualityMetrics } from "../types";

interface Props {
  metrics: CathLabQualityMetrics;
}

export function CathLabQuality({ metrics }: Props) {
  const fluoroTime = metrics.fluoroscopy_time || metrics.fluoroscopy_time_estimate;
  const contrast = metrics.contrast_volume || metrics.contrast_observations;
  const radiation = metrics.radiation_dose || metrics.radiation_dose_reading;

  if (!fluoroTime && !contrast && !radiation && metrics.cine_runs_count == null) return null;

  return (
    <div className="panel-section">
      <h2><Gauge size={14} />Cath Lab Metrics</h2>
      <div className="panel-section-body">
        {fluoroTime && (
          <div className="kv-row">
            <span className="kv-label">Fluoroscopy time</span>
            <span className="kv-value">{fluoroTime}</span>
          </div>
        )}
        {contrast && (
          <div className="kv-row">
            <span className="kv-label">Contrast</span>
            <span className="kv-value">{contrast}</span>
          </div>
        )}
        {radiation && (
          <div className="kv-row">
            <span className="kv-label">Radiation dose</span>
            <span className="kv-value">{radiation}</span>
          </div>
        )}
        {metrics.cine_runs_count != null && (
          <div className="kv-row">
            <span className="kv-label">Cine runs</span>
            <span className="kv-value">{metrics.cine_runs_count}</span>
          </div>
        )}
      </div>
    </div>
  );
}
