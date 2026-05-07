import { AlertTriangle } from "lucide-react";
import type { SafetyFlag } from "../types";
import { parseTimestamp } from "../utils/parseTimestamp";

interface Props {
  flags: SafetyFlag[];
  onSeek?: (time: number) => void;
}

export function SafetyFlags({ flags, onSeek }: Props) {
  if (flags.length === 0) return null;

  return (
    <div className="panel-section panel-section--primary panel-section--safety">
      <h2><AlertTriangle size={14} />Safety Flags ({flags.length})</h2>
      <div className="panel-section-body safety-flags">
        {flags.map((f, i) => {
          const time = parseTimestamp(f.timestamp);
          return (
            <div key={i} className="safety-flag-card">
              <span className="safety-flag-icon"><AlertTriangle size={12} /></span>
              <span className="safety-flag-text">{f.flag}</span>
              <button
                className="time-link"
                onClick={() => time !== null && onSeek?.(time)}
              >
                {f.timestamp}
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
}
