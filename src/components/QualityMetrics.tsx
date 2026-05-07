import { BarChart3, Check, X } from "lucide-react";
import type { QualityMetrics as QualityMetricsType } from "../types";

interface Props {
  metrics: QualityMetricsType;
}

export function QualityMetrics({ metrics }: Props) {
  const prep = metrics.bowel_prep;
  const completeness = metrics.exam_completeness;

  return (
    <div className="panel-section">
      <h2><BarChart3 size={14} />Quality Metrics</h2>
      <div className="panel-section-body quality-metrics">
        {prep && (
          <>
            <div className="quality-sub-label">Bowel Prep (BBPS)</div>
            <div className="bbps-grid">
              {prep.right_colon != null && (
                <div className="bbps-cell">
                  <span className="bbps-score">{prep.right_colon}</span>
                  <span className="bbps-label">Right</span>
                </div>
              )}
              {prep.transverse_colon != null && (
                <div className="bbps-cell">
                  <span className="bbps-score">{prep.transverse_colon}</span>
                  <span className="bbps-label">Transverse</span>
                </div>
              )}
              {prep.left_colon != null && (
                <div className="bbps-cell">
                  <span className="bbps-score">{prep.left_colon}</span>
                  <span className="bbps-label">Left</span>
                </div>
              )}
              {prep.total_score != null && (
                <div className="bbps-cell bbps-total">
                  <span className="bbps-score">{prep.total_score}</span>
                  <span className="bbps-label">Total</span>
                </div>
              )}
            </div>
            {prep.overall && (
              <div className="quality-overall">Overall: {prep.overall}</div>
            )}
          </>
        )}

        {completeness && (
          <>
            <div className="quality-sub-label">Exam Completeness</div>
            <div className="quality-checks">
              {completeness.cecum_reached != null && (
                <div className="quality-check">
                  {completeness.cecum_reached ? <Check size={12} /> : <X size={12} />}
                  Cecum reached
                </div>
              )}
              {completeness.terminal_ileum_intubated != null && (
                <div className="quality-check">
                  {completeness.terminal_ileum_intubated ? <Check size={12} /> : <X size={12} />}
                  Terminal ileum intubated
                </div>
              )}
              {completeness.retroflexion_performed != null && (
                <div className="quality-check">
                  {completeness.retroflexion_performed ? <Check size={12} /> : <X size={12} />}
                  Retroflexion performed
                </div>
              )}
            </div>
            {completeness.landmarks_seen && completeness.landmarks_seen.length > 0 && (
              <div className="timeline-landmarks">
                {completeness.landmarks_seen.map((lm, i) => (
                  <span key={i} className="landmark-tag">{lm}</span>
                ))}
              </div>
            )}
          </>
        )}

        {metrics.withdrawal_time_seconds != null && (
          <div className="quality-kv">
            <span className="quality-kv-label">Withdrawal Time</span>
            <span className="quality-kv-value">
              {Math.floor(metrics.withdrawal_time_seconds / 60)}m {metrics.withdrawal_time_seconds % 60}s
            </span>
          </div>
        )}

        {metrics.total_polyp_count != null && (
          <div className="quality-kv">
            <span className="quality-kv-label">Total Polyps</span>
            <span className="quality-kv-value">{metrics.total_polyp_count}</span>
          </div>
        )}
      </div>
    </div>
  );
}
