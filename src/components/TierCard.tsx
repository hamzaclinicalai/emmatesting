import { useState, useEffect, useMemo, useRef } from "react";
import { ChevronLeft, ChevronRight, ChevronsRight } from "lucide-react";
import type { TierResult } from "../types";
import { isResultVisible, formatWindow } from "../utils/visibility";
import type { ArrivedAtMap } from "../utils/visibility";
import { TierIcon } from "./TierIcon";

interface Props {
  tier: string;
  tierName: string;
  color: string;
  results: TierResult[];
  currentTime: number;
  arrivedAtMap: ArrivedAtMap;
  onSeek?: (time: number) => void;
}

export function TierCard({ tier, tierName, color, results, currentTime, arrivedAtMap, onSeek }: Props) {
  // null = auto (latest visible), number = user-selected index into visibleResults
  const [selectedIndex, setSelectedIndex] = useState<number | null>(null);
  const [hasNew, setHasNew] = useState(false);
  const prevVisibleCountRef = useRef(0);

  const visibleResults = useMemo(
    () => results.filter((r) => isResultVisible(tier, r, currentTime, arrivedAtMap)),
    [tier, results, currentTime, arrivedAtMap],
  );

  const totalResults = results.length;
  const visibleCount = visibleResults.length;

  // When a new result becomes visible
  useEffect(() => {
    if (visibleCount > prevVisibleCountRef.current) {
      if (selectedIndex !== null) {
        // User had navigated away — show "new" indicator
        setHasNew(true);
      }
      // If auto mode (null), it will naturally show latest
    }
    prevVisibleCountRef.current = visibleCount;
  }, [visibleCount, selectedIndex]);

  // Current display index (into visibleResults array)
  const displayIndex = selectedIndex !== null ? Math.min(selectedIndex, visibleCount - 1) : visibleCount - 1;
  const currentResult = visibleCount > 0 ? visibleResults[displayIndex] : null;

  const goNext = () => {
    if (displayIndex < visibleCount - 1) {
      setSelectedIndex(displayIndex + 1);
      if (displayIndex + 1 === visibleCount - 1) {
        setHasNew(false);
      }
    } else {
      // Already at latest — snap back to auto
      setSelectedIndex(null);
      setHasNew(false);
    }
  };

  const goPrev = () => {
    if (displayIndex > 0) {
      setSelectedIndex(displayIndex - 1);
    }
  };

  const goToLatest = () => {
    setSelectedIndex(null);
    setHasNew(false);
  };

  // Waiting state
  if (visibleCount === 0) {
    return (
      <div className="tier-card tier-card-waiting">
        <div className="tier-card-header">
          <span className="tier-card-badge" style={{ backgroundColor: color }}><TierIcon tier={tier} size={12} /></span>
          <span className="tier-card-name">{tierName}</span>
          {totalResults > 0 && <span className="tier-card-count">{totalResults} arriving...</span>}
        </div>
        <div className="tier-card-body-waiting">
          <span className="tier-card-pulse" />
          Waiting for results...
        </div>
      </div>
    );
  }

  const activity = currentResult?.primary_activity || "";
  const analysis = currentResult?.segment_analysis || "";
  const isError = (!activity && !analysis) || activity.toLowerCase() === "error";

  return (
    <div className="tier-card" key={`${tier}-${displayIndex}`}>
      <div className="tier-card-header">
        <span className="tier-card-badge" style={{ backgroundColor: color }}><TierIcon tier={tier} size={12} /></span>
        <span className="tier-card-name">{tierName}</span>
        {currentResult && (
          <button
            className="tier-card-time"
            onClick={() => onSeek?.(currentResult.window.start_offset)}
          >
            {formatWindow(currentResult.window.start_offset, currentResult.window.end_offset)}
          </button>
        )}
        <span className="tier-card-spacer" />
        <div className="tier-card-nav">
          <button
            className="tier-card-nav-btn"
            onClick={goPrev}
            disabled={displayIndex <= 0}
            title="Previous result"
          >
            <ChevronLeft size={13} />
          </button>
          <span className="tier-card-nav-count">{displayIndex + 1}/{visibleCount}</span>
          <button
            className={`tier-card-nav-btn${hasNew ? " tier-card-nav-new" : ""}`}
            onClick={goNext}
            disabled={visibleCount <= 1 && selectedIndex === null}
            title={hasNew ? "New result available — click to view" : "Next result"}
          >
            <ChevronRight size={13} />
            {hasNew && <span className="tier-card-new-dot" />}
          </button>
        </div>
      </div>

      {isError ? (
        <div className="tier-card-body tier-card-body-error">
          Analysis error — window skipped
        </div>
      ) : (
        <div className="tier-card-body tier-card-body-content">
          {activity && <div className="tier-card-activity">{activity}</div>}
          {analysis && <p className="tier-card-analysis">{analysis}</p>}
          <div className="tier-card-meta">
            {currentResult?.anatomical_location && (
              <span className="tier-card-tag tier-card-tag-location">{currentResult.anatomical_location}</span>
            )}
            {currentResult?.instruments_detected?.map((inst) => (
              <span key={inst} className="tier-card-tag tier-card-tag-instrument">{inst}</span>
            ))}
            {currentResult?.safety_flags?.map((flag) => (
              <span key={flag} className="tier-card-tag tier-card-tag-safety">{flag}</span>
            ))}
          </div>
          {currentResult?.brief_event && currentResult.brief_event !== "Procedure continues" && (
            <p className="tier-card-event">{currentResult.brief_event}</p>
          )}
        </div>
      )}

      {selectedIndex !== null && selectedIndex < visibleCount - 1 && (
        <button className="tier-card-snap-latest" onClick={goToLatest}>
          <ChevronsRight size={13} style={{ verticalAlign: "middle", marginRight: 3 }} />
          Jump to latest
        </button>
      )}
    </div>
  );
}
