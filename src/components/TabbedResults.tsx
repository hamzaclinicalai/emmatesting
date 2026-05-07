import { useState, useMemo } from "react";
import type { PipelineState, TierResult } from "../types";
import type { ArrivedAtMap } from "../utils/visibility";
import { isResultVisible, formatWindow } from "../utils/visibility";
import { TierIcon } from "./TierIcon";

const TIER_CONFIG = [
  { key: "active" as const, tier: "A", name: "Active", color: "#339af0" },
  { key: "deep" as const, tier: "D", name: "Deep", color: "#7950f2" },
  { key: "short" as const, tier: "S", name: "Short", color: "#f59f00" },
  { key: "long" as const, tier: "L", name: "Long", color: "#e64980" },
];

type TabId = "active" | "deep" | "short" | "long";

function getResultsForTier(state: PipelineState, key: "active" | "deep" | "short" | "long"): TierResult[] {
  switch (key) {
    case "active": return state.activeResults;
    case "deep": return state.deepResults;
    case "short": return state.shortResults;
    case "long": return state.longResults;
  }
}

interface Props {
  state: PipelineState;
  currentTime: number;
  onSeek: (time: number) => void;
  arrivedAtMap: ArrivedAtMap;
  videoFinished: boolean;
}

export function TabbedResults({ state, currentTime, onSeek, arrivedAtMap, videoFinished }: Props) {
  const [activeTab, setActiveTab] = useState<TabId>("active");
  const [showAllMap, setShowAllMap] = useState<Record<string, boolean>>({});

  const effectiveTime = videoFinished ? Infinity : currentTime;

  return (
    <div className="tabbed-results">
      {/* Tab bar */}
      <div className="tier-tab-bar">
        {TIER_CONFIG.map(({ key, tier, name, color }) => {
          const results = getResultsForTier(state, key);
          const visibleCount = results.filter((r) =>
            isResultVisible(tier, r, effectiveTime, arrivedAtMap)
          ).length;

          return (
            <button
              key={key}
              className={`tier-tab${activeTab === key ? " tier-tab-selected" : ""}`}
              style={activeTab === key ? { borderColor: color, color } : undefined}
              onClick={() => setActiveTab(key)}
            >
              <TierIcon tier={tier} size={13} />
              <span>{name}</span>
              {visibleCount > 0 && <span className="tier-tab-count">{visibleCount}</span>}
            </button>
          );
        })}
      </div>

      {/* Tab content */}
      <div className="tier-tab-content">
        <TierResultsList
          tier={TIER_CONFIG.find((t) => t.key === activeTab)!}
          results={getResultsForTier(state, activeTab)}
          currentTime={effectiveTime}
          arrivedAtMap={arrivedAtMap}
          onSeek={onSeek}
          showAll={!!showAllMap[activeTab]}
          onToggleShowAll={() =>
            setShowAllMap((prev) => ({ ...prev, [activeTab]: !prev[activeTab] }))
          }
        />
      </div>

      {/* Error */}
      {state.phase === "error" && (
        <div className="panel-section">
          <div className="pipeline-error">{state.error || "Unknown error occurred"}</div>
        </div>
      )}
    </div>
  );
}

/* --- Per-tier results list --- */

interface TierResultsListProps {
  tier: (typeof TIER_CONFIG)[number];
  results: TierResult[];
  currentTime: number;
  arrivedAtMap: ArrivedAtMap;
  onSeek: (time: number) => void;
  showAll: boolean;
  onToggleShowAll: () => void;
}

function TierResultsList({
  tier,
  results,
  currentTime,
  arrivedAtMap,
  onSeek,
  showAll,
  onToggleShowAll,
}: TierResultsListProps) {
  const visible = useMemo(
    () =>
      results
        .filter((r) => isResultVisible(tier.tier, r, currentTime, arrivedAtMap))
        .sort((a, b) => b.window.end_offset - a.window.end_offset),
    [tier.tier, results, currentTime, arrivedAtMap],
  );

  if (visible.length === 0) {
    return (
      <div className="tier-results-empty">
        No {tier.name.toLowerCase()} results yet
      </div>
    );
  }

  const displayed = showAll ? visible : visible.slice(0, 5);
  const hasMore = visible.length > 5;

  return (
    <div className="tier-results-list">
      {displayed.map((r, i) => (
        <ResultCard
          key={`${tier.tier}-${r.window.index}`}
          result={r}
          color={tier.color}
          onSeek={onSeek}
          isLatest={i === 0}
        />
      ))}
      {hasMore && (
        <button className="show-all-btn" onClick={onToggleShowAll}>
          {showAll ? "Show less" : `Show all ${visible.length} results`}
        </button>
      )}
    </div>
  );
}

/* --- Individual result card --- */

interface ResultCardProps {
  result: TierResult;
  color: string;
  onSeek: (time: number) => void;
  isLatest: boolean;
}

function ResultCard({ result, color, onSeek, isLatest }: ResultCardProps) {
  const activity = result.primary_activity || "";
  const analysis = result.segment_analysis || "";
  const isError = (!activity && !analysis) || activity.toLowerCase() === "error";

  return (
    <div className={`result-card${isLatest ? " result-card-latest" : ""}`} style={{ borderLeftColor: color }}>
      <div className="result-card-header">
        <button className="result-card-time" onClick={() => onSeek(result.window.start_offset)}>
          {formatWindow(result.window.start_offset, result.window.end_offset)}
        </button>
        {activity && !isError && <span className="result-card-activity">{activity}</span>}
      </div>

      {isError ? (
        <div className="result-card-error">Analysis error — window skipped</div>
      ) : (
        <>
          {analysis && <p className="result-card-analysis">{analysis}</p>}
          {(result.anatomical_location || result.instruments_detected?.length || result.safety_flags?.length) && (
            <div className="result-card-meta">
              {result.anatomical_location && (
                <span className="tier-card-tag tier-card-tag-location">{result.anatomical_location}</span>
              )}
              {result.instruments_detected?.map((inst) => (
                <span key={inst} className="tier-card-tag tier-card-tag-instrument">{inst}</span>
              ))}
              {result.safety_flags?.map((flag) => (
                <span key={flag} className="tier-card-tag tier-card-tag-safety">{flag}</span>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}

