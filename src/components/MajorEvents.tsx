import { Milestone } from "lucide-react";
import type { MajorEvent } from "../types";
import { parseTimestamp } from "../utils/parseTimestamp";

interface Props {
  events: MajorEvent[];
  onSeek?: (time: number) => void;
}

export function MajorEvents({ events, onSeek }: Props) {
  if (!events || events.length === 0) return null;

  return (
    <div className="panel-section">
      <h2><Milestone size={14} />Major Events ({events.length})</h2>
      <div className="panel-section-body major-events">
        {events.map((e, i) => {
          const time = parseTimestamp(e.timestamp);
          return (
            <div key={i} className="major-event-card">
              <span className="major-event-text">{e.description}</span>
              {e.timestamp && (
                <button
                  className="time-link"
                  onClick={() => time !== null && onSeek?.(time)}
                >
                  {e.timestamp}
                </button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
