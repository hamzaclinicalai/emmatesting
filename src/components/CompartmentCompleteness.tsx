import { LayoutGrid } from "lucide-react";
import type { CompartmentCompleteness as CompartmentCompletenessType, CompartmentStatus } from "../types";

interface Props {
  compartments: CompartmentCompletenessType;
}

function normalize(val: boolean | CompartmentStatus): CompartmentStatus {
  if (typeof val === "boolean") return { inspected: val, confidence: "high" };
  return val;
}

export function CompartmentCompleteness({ compartments }: Props) {
  const entries = Object.entries(compartments);
  if (entries.length === 0) return null;

  return (
    <div className="panel-section">
      <h2><LayoutGrid size={14} />Compartment Completeness</h2>
      <div className="panel-section-body">
        <div className="compartment-grid">
          {entries.map(([name, raw]) => {
            const status = normalize(raw);
            return (
              <div
                key={name}
                className={`compartment-cell ${status.inspected ? "inspected" : "not-inspected"}`}
              >
                <span className="compartment-name">{name.replace(/_/g, " ")}</span>
                <span className="compartment-status">
                  {status.inspected ? "Inspected" : "Not inspected"}
                </span>
                {status.confidence !== "high" && (
                  <span className="compartment-confidence">{status.confidence}</span>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
