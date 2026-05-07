/**
 * Parse a single timestamp token ("HH:MM:SS" or "MM:SS") → seconds, or null.
 * Handles optional leading/trailing whitespace.
 */
function parseSingle(token: string): number | null {
  const trimmed = token.trim();
  if (!trimmed) return null;
  const parts = trimmed.split(":").map(Number);
  if (parts.some(isNaN)) return null;
  if (parts.length === 3) return parts[0] * 3600 + parts[1] * 60 + parts[2];
  if (parts.length === 2) return parts[0] * 60 + parts[1];
  return null;
}

/**
 * Parse "HH:MM:SS", "MM:SS", or range "HH:MM:SS - HH:MM:SS" → seconds of the
 * *first* (start) timestamp. Returns null if the format is unrecognised.
 */
export function parseTimestamp(ts?: string): number | null {
  if (!ts) return null;
  // Handle range formats: "HH:MM:SS - HH:MM:SS" or "MM:SS-MM:SS"
  const dashIdx = ts.indexOf(" - ");
  if (dashIdx !== -1) {
    return parseSingle(ts.slice(0, dashIdx));
  }
  return parseSingle(ts);
}

/**
 * Collect every parseable timestamp (in seconds) from a FinalAnalysis-shaped
 * object so we can find the minimum (≈ video start in OSD time).
 */
export function collectTimestamps(fa: {
  timeline?: {
    procedure_start?: string;
    cecum_reached?: string;
    withdrawal_start?: string;
    procedure_end?: string;
    landmarks?: { timestamp: string }[];
  };
  findings: { timestamp?: string }[];
  interventions: { timestamp_start?: string; timestamp_end?: string }[];
  safety_flags: { timestamp: string }[];
  major_events?: { timestamp: string }[];
}): number[] {
  const times: number[] = [];
  const add = (s?: string) => {
    const t = parseTimestamp(s);
    if (t !== null) times.push(t);
  };

  add(fa.timeline?.procedure_start);
  add(fa.timeline?.cecum_reached);
  add(fa.timeline?.withdrawal_start);
  add(fa.timeline?.procedure_end);
  fa.timeline?.landmarks?.forEach((l) => add(l.timestamp));
  fa.findings.forEach((f) => add(f.timestamp));
  fa.interventions.forEach((i) => { add(i.timestamp_start); add(i.timestamp_end); });
  fa.safety_flags.forEach((f) => add(f.timestamp));
  fa.major_events?.forEach((e) => add(e.timestamp));

  return times;
}

/**
 * Determine the base offset (in seconds) that should be subtracted from every
 * parsed OSD timestamp to yield a video-relative time.
 *
 * Heuristic: if the minimum timestamp across the report exceeds a threshold
 * (30 minutes — no typical surgical video is >30 min from 00:00:00), it's an
 * absolute OSD clock time and we return the minimum as the base.
 * Otherwise timestamps are already video-relative and we return 0.
 */
const OSD_THRESHOLD = 30 * 60; // 30 minutes in seconds

export function computeBaseOffset(fa: Parameters<typeof collectTimestamps>[0]): number {
  const times = collectTimestamps(fa);
  if (times.length === 0) return 0;
  const min = Math.min(...times);
  return min > OSD_THRESHOLD ? min : 0;
}
