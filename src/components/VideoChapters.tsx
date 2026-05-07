import { Search, Wrench, AlertTriangle, Activity } from "lucide-react";
import type { FinalAnalysis } from "../types";
import { parseTimestamp } from "../utils/parseTimestamp";

interface Props {
  analysis: FinalAnalysis;
  onSeek: (time: number) => void;
}

interface Chapter {
  label: string;
  timestamp: string;
  seconds: number;
  icon: "finding" | "intervention" | "safety" | "event";
}

function formatTime(s: number): string {
  const m = Math.floor(s / 60);
  const sec = Math.floor(s % 60);
  return `${m}:${sec.toString().padStart(2, "0")}`;
}

export function VideoChapters({ analysis, onSeek }: Props) {
  const chapters: Chapter[] = [];

  for (const f of analysis.findings) {
    if (!f.timestamp) continue;
    const s = parseTimestamp(f.timestamp);
    if (s === null) continue;
    const id = f.finding_id || f.lesion_id || f.id || "";
    chapters.push({
      label: id ? `${id}: ${f.description || "Finding"}` : f.description || "Finding",
      timestamp: f.timestamp,
      seconds: s,
      icon: "finding",
    });
  }

  for (const intv of analysis.interventions) {
    if (!intv.timestamp_start) continue;
    const s = parseTimestamp(intv.timestamp_start);
    if (s === null) continue;
    const tech = typeof intv.technique === "string" ? intv.technique : intv.technique?.type ?? "Intervention";
    chapters.push({ label: tech, timestamp: intv.timestamp_start, seconds: s, icon: "intervention" });
  }

  for (const sf of analysis.safety_flags) {
    const s = parseTimestamp(sf.timestamp);
    if (s === null) continue;
    chapters.push({ label: sf.flag, timestamp: sf.timestamp, seconds: s, icon: "safety" });
  }

  for (const ev of analysis.major_events ?? []) {
    const s = parseTimestamp(ev.timestamp);
    if (s === null) continue;
    chapters.push({ label: ev.description, timestamp: ev.timestamp, seconds: s, icon: "event" });
  }

  chapters.sort((a, b) => a.seconds - b.seconds);

  if (chapters.length === 0) return null;

  const iconMap = {
    finding: <Search size={11} />,
    intervention: <Wrench size={11} />,
    safety: <AlertTriangle size={11} />,
    event: <Activity size={11} />,
  };

  return (
    <div className="video-chapters">
      <div className="video-chapters-header">Jump to</div>
      <div className="video-chapters-list">
        {chapters.map((ch, i) => (
          <button
            key={i}
            className={`video-chapter video-chapter--${ch.icon}`}
            onClick={() => onSeek(ch.seconds)}
          >
            <span className="video-chapter-icon">{iconMap[ch.icon]}</span>
            <span className="video-chapter-time">{formatTime(ch.seconds)}</span>
            <span className="video-chapter-label">{ch.label}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
