import { Wrench } from "lucide-react";
import type { Intervention } from "../types";
import { parseTimestamp } from "../utils/parseTimestamp";

interface Props {
  interventions: Intervention[];
  onSeek?: (time: number) => void;
}

function getTechniqueName(technique?: string | { type?: string }): string {
  if (!technique) return "—";
  if (typeof technique === "string") return technique;
  return technique.type || "—";
}

function getDetail(intv: Intervention): string | null {
  const parts: string[] = [];
  if (intv.device) parts.push(intv.device);
  if (intv.details) parts.push(intv.details);
  if (intv.samples_count != null) parts.push(`${intv.samples_count} sample${intv.samples_count !== 1 ? "s" : ""}`);
  if (intv.bleeding_severity && intv.bleeding_severity !== "none") parts.push(`bleeding: ${intv.bleeding_severity}`);
  if (intv.clip_count != null) parts.push(`${intv.clip_count} clip${intv.clip_count !== 1 ? "s" : ""}`);
  if (intv.structure) parts.push(intv.structure.replace(/_/g, " "));
  return parts.length > 0 ? parts.join(" · ") : null;
}

export function InterventionsTable({ interventions, onSeek }: Props) {
  if (interventions.length === 0) return null;

  const hasTimi = interventions.some(i => i.timi_flow_pre != null || i.timi_flow_post != null);
  const hasDetails = interventions.some(i => getDetail(i) !== null);

  return (
    <div className="panel-section panel-section--primary panel-section--interventions">
      <h2><Wrench size={14} />Interventions ({interventions.length})</h2>
      <div className="panel-section-body findings-table">
        <table>
          <thead>
            <tr>
              <th>Technique</th>
              <th>Finding</th>
              {hasDetails && <th>Details</th>}
              {hasTimi && <th>TIMI</th>}
              {!hasTimi && <th>Instruments</th>}
              <th>Time</th>
            </tr>
          </thead>
          <tbody>
            {interventions.map((intv, i) => {
              const findingRef = intv.finding_id || intv.lesion_id || "—";
              const instruments = intv.instruments?.join(", ") || "—";
              const time = parseTimestamp(intv.timestamp_start);
              const timeDisplay = [intv.timestamp_start, intv.timestamp_end]
                .filter(Boolean)
                .join(" – ");
              const detail = getDetail(intv);
              return (
                <tr key={i}>
                  <td>{getTechniqueName(intv.technique)}</td>
                  <td className="finding-id">{findingRef}</td>
                  {hasDetails && <td className="finding-desc">{detail || "—"}</td>}
                  {hasTimi && (
                    <td>
                      {intv.timi_flow_pre != null && intv.timi_flow_post != null
                        ? `${intv.timi_flow_pre} → ${intv.timi_flow_post}`
                        : intv.timi_flow_post != null
                          ? `→ ${intv.timi_flow_post}`
                          : "—"}
                    </td>
                  )}
                  {!hasTimi && <td>{instruments}</td>}
                  <td>
                    {timeDisplay ? (
                      <button
                        className="time-link"
                        onClick={() => time !== null && onSeek?.(time)}
                      >
                        {timeDisplay}
                      </button>
                    ) : (
                      "—"
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
