import type { TierProgress } from "../types";

const TIER_LABELS: Record<string, { label: string; color: string }> = {
  active: { label: "A", color: "#339af0" },
  deep: { label: "D", color: "#7950f2" },
  short: { label: "S", color: "#f59f00" },
  long: { label: "L", color: "#e64980" },
};

const SYNTHESIS_PHASES = ["consolidation", "verification", "narrative"] as const;

interface Props {
  tierProgress: TierProgress;
  phase: string;
}

export function ProgressIndicator({ tierProgress, phase }: Props) {
  const synthIdx = SYNTHESIS_PHASES.indexOf(phase as typeof SYNTHESIS_PHASES[number]);

  return (
    <div className="progress-indicator">
      <div className="tier-progress-bars">
        {(Object.keys(TIER_LABELS) as Array<keyof TierProgress>).map((tier) => {
          const { label, color } = TIER_LABELS[tier];
          const { done, total } = tierProgress[tier];
          const pct = total > 0 ? (done / total) * 100 : 0;
          return (
            <div key={tier} className="tier-bar">
              <span className="tier-bar-label">
                {label}:{done}/{total}
              </span>
              <div className="progress-bar-track tier-track">
                <div
                  className="progress-bar-fill"
                  style={{ width: `${pct}%`, backgroundColor: color }}
                />
              </div>
            </div>
          );
        })}
      </div>
      {synthIdx >= 0 && (
        <div className="synthesis-steps">
          {SYNTHESIS_PHASES.map((sp, i) => (
            <span
              key={sp}
              className={`synth-step ${i < synthIdx ? "done" : i === synthIdx ? "active" : ""}`}
            >
              {sp}
            </span>
          ))}
        </div>
      )}
      {phase === "processing" && (
        <div className="synthesis-steps">
          <span className="synth-step active">processing tiers...</span>
        </div>
      )}
    </div>
  );
}
