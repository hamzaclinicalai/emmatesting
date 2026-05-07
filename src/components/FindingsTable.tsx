import { Search } from "lucide-react";
import type { Finding } from "../types";
import { parseTimestamp } from "../utils/parseTimestamp";

interface Props {
  findings: Finding[];
  onSeek?: (time: number) => void;
}

function getLocation(f: Finding): string {
  if (f.vessel) return f.vessel.replace(/_/g, " ");
  if (!f.location) return "—";
  if (typeof f.location === "string") return f.location;
  return f.location.segment || "—";
}

function getClassification(f: Finding): string {
  return (
    f.outerbridge_grade ||
    f.paris_classification ||
    f.classification ||
    f.acc_aha_type ||
    ""
  );
}

export function FindingsTable({ findings, onSeek }: Props) {
  if (findings.length === 0) return null;

  const hasAngio = findings.some(f => f.stenosis_percent != null || f.timi_flow != null);
  const hasSize = findings.some(f => f.size_mm != null || f.size);

  return (
    <div className="panel-section panel-section--primary panel-section--findings">
      <h2><Search size={14} />Findings ({findings.length})</h2>
      <div className="panel-section-body findings-table">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Location</th>
              <th>Description</th>
              <th>Class</th>
              {hasAngio && <th>Stenosis</th>}
              {hasAngio && <th>TIMI</th>}
              {hasSize && <th>Size</th>}
              <th>Time</th>
            </tr>
          </thead>
          <tbody>
            {findings.map((f, i) => {
              const id = f.finding_id || f.lesion_id || f.id || `F${i + 1}`;
              const classification = getClassification(f);
              const time = parseTimestamp(f.timestamp);
              return (
                <tr key={i}>
                  <td className="finding-id">{id}</td>
                  <td>{getLocation(f)}</td>
                  <td className="finding-desc">{f.description || f.morphology || "—"}</td>
                  <td>{classification || "—"}</td>
                  {hasAngio && (
                    <td>
                      {f.stenosis_percent != null
                        ? `${f.stenosis_percent}%${f.acc_aha_type ? ` ${f.acc_aha_type}` : ""}`
                        : "—"}
                    </td>
                  )}
                  {hasAngio && (
                    <td>{f.timi_flow != null ? f.timi_flow : "—"}</td>
                  )}
                  {hasSize && (
                    <td>{f.size_mm != null ? `${f.size_mm}mm` : f.size || "—"}</td>
                  )}
                  <td>
                    {f.timestamp ? (
                      <button
                        className="time-link"
                        onClick={() => time !== null && onSeek?.(time)}
                      >
                        {f.timestamp}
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
