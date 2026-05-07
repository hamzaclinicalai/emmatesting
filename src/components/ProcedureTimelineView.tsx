import { Clock } from "lucide-react";
import type { ProcedureTimeline } from "../types";
import { parseTimestamp } from "../utils/parseTimestamp";

interface Props {
  timeline: ProcedureTimeline;
  onSeek?: (time: number) => void;
}

interface Milestone {
  label: string;
  timestamp: string;
}

export function ProcedureTimelineView({ timeline, onSeek }: Props) {
  const milestones: Milestone[] = [];
  if (timeline.procedure_start) milestones.push({ label: "Procedure Start", timestamp: timeline.procedure_start });
  if (timeline.cecum_reached) milestones.push({ label: "Cecum Reached", timestamp: timeline.cecum_reached });
  if (timeline.withdrawal_start) milestones.push({ label: "Withdrawal Start", timestamp: timeline.withdrawal_start });
  if (timeline.procedure_end) milestones.push({ label: "Procedure End", timestamp: timeline.procedure_end });

  const landmarks = timeline.landmarks ?? [];
  if (milestones.length === 0 && landmarks.length === 0) return null;

  return (
    <div className="panel-section">
      <h2><Clock size={14} />Procedure Timeline</h2>
      <div className="panel-section-body procedure-timeline">
        {milestones.map((ms, i) => {
          const time = parseTimestamp(ms.timestamp);
          return (
            <div key={i} className="timeline-milestone">
              <span className="timeline-dot" />
              <span className="timeline-label">{ms.label}</span>
              <button
                className="time-link"
                onClick={() => time !== null && onSeek?.(time)}
              >
                {ms.timestamp}
              </button>
            </div>
          );
        })}

        {landmarks.length > 0 && (
          <div className="timeline-landmarks">
            {landmarks.map((lm, i) => (
              <span key={i} className="landmark-tag">
                {lm.name}{lm.timestamp ? ` @ ${lm.timestamp}` : ""}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
