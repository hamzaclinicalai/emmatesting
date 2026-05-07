import type { TierProgress } from "../types";

function formatTierProgress(tp: TierProgress): string {
  const parts: string[] = [];
  for (const [key, val] of Object.entries(tp)) {
    if (val.total > 0) {
      const label = key === "active" ? "A" : key === "deep" ? "D" : key === "short" ? "S" : "L";
      parts.push(`${label}: ${val.done}/${val.total}`);
    }
  }
  return parts.join("  ");
}

export function InitializingState({
  phase,
  uploadProgress,
  tierProgress,
  statusMessage,
}: {
  phase: string;
  uploadProgress: number;
  tierProgress: TierProgress;
  statusMessage?: string | null;
}) {
  let message: string;
  if (phase === "uploading") {
    message = uploadProgress > 0 ? `Uploading video... ${Math.round(uploadProgress)}%` : "Uploading video...";
  } else {
    const progress = formatTierProgress(tierProgress);
    message = progress || statusMessage || "Connecting to analysis pipeline...";
  }

  return (
    <div className="initializing-state">
      <div className="initializing-dot" />
      <div className="initializing-title">Initializing Analysis System</div>
      <div className="initializing-sub">{message}</div>
    </div>
  );
}
