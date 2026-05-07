import { useMemo } from "react";
import { Eye } from "lucide-react";
import type { PipelineState, TierResult } from "../types";
import type { ArrivedAtMap } from "../utils/visibility";
import { isResultVisible, formatWindow } from "../utils/visibility";
import { TierIcon } from "./TierIcon";

const TIER_COLORS: Record<string, string> = {
  A: "#339af0",
  D: "#7950f2",
};

const TIER_NAMES: Record<string, string> = {
  A: "Active Thinking",
  D: "Mid-Term Memory",
};

interface Props {
  state: PipelineState;
  currentTime: number;
  arrivedAtMap: ArrivedAtMap;
  onSeek?: (time: number) => void;
}

export interface TaggedResult {
  tier: string;
  result: TierResult;
}

export function useLatestObservation(state: PipelineState, currentTime: number, arrivedAtMap: ArrivedAtMap): TaggedResult | null {
  const effectiveTime = state.phase === "complete" ? Infinity : currentTime;

  return useMemo(() => {
    const candidates: TaggedResult[] = [];

    for (const r of state.activeResults) {
      if (isResultVisible("A", r, effectiveTime, arrivedAtMap)) {
        candidates.push({ tier: "A", result: r });
      }
    }
    for (const r of state.deepResults) {
      if (isResultVisible("D", r, effectiveTime, arrivedAtMap)) {
        candidates.push({ tier: "D", result: r });
      }
    }

    if (candidates.length === 0) return null;

    // Pick the result whose end_offset is closest to (but not exceeding) current time.
    // This prevents showing a later segment that's technically "visible" via catch-up
    // but whose window the viewer hasn't reached yet.
    if (effectiveTime === Infinity) {
      // Complete: just show the latest
      candidates.sort((a, b) => b.result.window.end_offset - a.result.window.end_offset);
      return candidates[0];
    }

    // Filter to results whose window end is <= current playback time,
    // then pick the latest among those.
    const atOrBefore = candidates.filter((c) => c.result.window.end_offset <= effectiveTime);
    const pool = atOrBefore.length > 0 ? atOrBefore : candidates;
    pool.sort((a, b) => b.result.window.end_offset - a.result.window.end_offset);
    return pool[0];
  }, [state.activeResults, state.deepResults, effectiveTime, arrivedAtMap]);
}

export function CurrentObservation({ state, currentTime, arrivedAtMap, onSeek }: Props) {
  const latest = useLatestObservation(state, currentTime, arrivedAtMap);

  if (!latest) {
    return (
      <div className="observation-card">
        <div className="observation-card-header">
          <Eye size={13} />
          <span>Current Observation</span>
        </div>
        <div className="observation-card-empty">
          Waiting for first result...
        </div>
      </div>
    );
  }

  const { tier, result } = latest;
  const activity = result.primary_activity || "";
  const analysis = result.segment_analysis || "";
  const color = TIER_COLORS[tier] || "#888";

  return (
    <div className="observation-card">
      <div className="observation-card-header">
        <Eye size={13} />
        <span>Current Observation</span>
        <span className={`observation-badge${tier === "A" ? " observation-badge-live" : ""}`} style={tier !== "A" ? { backgroundColor: color } : undefined}>
          <TierIcon tier={tier} size={11} />
        </span>
        <span className="observation-tier-name" style={{ color }}>{TIER_NAMES[tier]}</span>
        <button
          className="observation-time"
          onClick={() => onSeek?.(result.window.start_offset)}
        >
          {formatWindow(result.window.start_offset, result.window.end_offset)}
        </button>
      </div>

      <div className="observation-body">
        {activity && <div className="observation-activity">{activity}</div>}
        {analysis && <p className="observation-analysis">{analysis}</p>}

        {result.safety_flags && result.safety_flags.length > 0 && (
          <div className="observation-meta">
            {result.safety_flags.map((flag) => (
              <span key={flag} className="tier-card-tag tier-card-tag-safety">{flag}</span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
