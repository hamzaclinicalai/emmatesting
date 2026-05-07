import { useMemo } from "react";
import { Search, Wrench, AlertTriangle, Clock, Activity, ShieldCheck, Heart, Gauge } from "lucide-react";
import type { Finding, Intervention, SafetyFlag, QualityMetrics, ProcedureTimeline, CriticalViewOfSafety, CathLabQualityMetrics } from "../types";
import { parseTimestamp } from "../utils/parseTimestamp";
import { deduplicateSafetyFlags } from "../utils/normalizeSafetyFlags";

interface Props {
  summary: string;
  findings: Finding[];
  interventions: Intervention[];
  safetyFlags: SafetyFlag[];
  qualityMetrics?: QualityMetrics;
  timeline?: ProcedureTimeline;
  criticalViewOfSafety?: CriticalViewOfSafety;
  cathLabQuality?: CathLabQualityMetrics;
}

function computeDuration(timeline?: ProcedureTimeline): string | null {
  if (!timeline?.procedure_start || !timeline?.procedure_end) return null;
  const start = parseTimestamp(timeline.procedure_start);
  const end = parseTimestamp(timeline.procedure_end);
  if (start === null || end === null) return null;
  const diff = Math.round(end - start);
  if (diff <= 0) return null;
  const mins = Math.floor(diff / 60);
  const secs = diff % 60;
  return mins > 0 ? `${mins}m ${secs}s` : `${secs}s`;
}

function bbpsTotal(qm?: QualityMetrics): number | null {
  const bp = qm?.bowel_prep;
  if (!bp) return null;
  const { right_colon, transverse_colon, left_colon, total_score } = bp;
  if (total_score != null) return total_score;
  if (right_colon != null && transverse_colon != null && left_colon != null) {
    return right_colon + transverse_colon + left_colon;
  }
  return null;
}

export function NarrativeSummary({
  summary,
  findings,
  interventions,
  safetyFlags,
  qualityMetrics,
  timeline,
  criticalViewOfSafety,
  cathLabQuality,
}: Props) {
  const duration = computeDuration(timeline);
  const bbps = bbpsTotal(qualityMetrics);
  const bestTimi = useMemo(() => {
    const posts = interventions.map(i => i.timi_flow_post).filter((v): v is number => v != null);
    return posts.length > 0 ? Math.max(...posts) : null;
  }, [interventions]);
  const fluoroTime = cathLabQuality?.fluoroscopy_time || cathLabQuality?.fluoroscopy_time_estimate;
  const dedupedFlags = useMemo(() => deduplicateSafetyFlags(safetyFlags), [safetyFlags]);
  const flagCount = dedupedFlags.length;

  return (
    <div className="panel-section panel-section--hero">
      <div className="panel-section-body">
        <h2>Procedure Note</h2>
        <div className="hero-narrative-text">{summary}</div>
      </div>
      <div className="hero-stats">
        <span className="hero-stat">
          <Search size={12} />
          <span className="hero-stat-value">{findings.length}</span>
          <span className="hero-stat-label">Findings</span>
        </span>
        <span className="hero-stat">
          <Wrench size={12} />
          <span className="hero-stat-value">{interventions.length}</span>
          <span className="hero-stat-label">Interventions</span>
        </span>
        <span className={`hero-stat${flagCount > 0 ? " hero-stat--warning" : ""}`}>
          <AlertTriangle size={12} />
          <span className="hero-stat-value">{flagCount}</span>
          <span className="hero-stat-label">Safety Flags</span>
        </span>
        {duration && (
          <span className="hero-stat">
            <Clock size={12} />
            <span className="hero-stat-value">{duration}</span>
            <span className="hero-stat-label">Duration</span>
          </span>
        )}
        {bbps !== null && (
          <span className="hero-stat">
            <Activity size={12} />
            <span className="hero-stat-value">{bbps}</span>
            <span className="hero-stat-label">BBPS</span>
          </span>
        )}
        {criticalViewOfSafety?.cvs_achieved != null && (
          <span className={`hero-stat${!criticalViewOfSafety.cvs_achieved ? " hero-stat--warning" : ""}`}>
            <ShieldCheck size={12} />
            <span className="hero-stat-value">{criticalViewOfSafety.cvs_achieved ? "\u2713" : "\u2717"}</span>
            <span className="hero-stat-label">CVS</span>
          </span>
        )}
        {bestTimi !== null && (
          <span className="hero-stat">
            <Heart size={12} />
            <span className="hero-stat-value">TIMI {bestTimi}</span>
            <span className="hero-stat-label">Post-PCI</span>
          </span>
        )}
        {fluoroTime && (
          <span className="hero-stat">
            <Gauge size={12} />
            <span className="hero-stat-value">{fluoroTime}</span>
            <span className="hero-stat-label">Fluoro</span>
          </span>
        )}
      </div>
    </div>
  );
}
