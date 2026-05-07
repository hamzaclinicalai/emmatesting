import type { SafetyFlag } from "../types";
import { parseTimestamp } from "./parseTimestamp";

/**
 * Normalize a safety flag label to a canonical form for deduplication.
 * "active_bleeding", "Active bleeding", "active bleeding", "bleeding" variations
 * all map to the same key.
 */
function normalizeKey(flag: string): string {
  return flag
    .toLowerCase()
    .replace(/_/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

/** Title case: "active bleeding" → "Active Bleeding" */
function titleCase(s: string): string {
  return s.replace(/\b\w/g, (c) => c.toUpperCase());
}

/**
 * Deduplicate safety flags by normalized label.
 * Keeps the earliest timestamp per unique flag.
 * Returns flags with clean, title-cased labels.
 */
export function deduplicateSafetyFlags(flags: SafetyFlag[]): SafetyFlag[] {
  const seen = new Map<string, SafetyFlag>();

  for (const f of flags) {
    const key = normalizeKey(f.flag);
    const existing = seen.get(key);
    if (!existing) {
      seen.set(key, { timestamp: f.timestamp, flag: titleCase(key) });
    } else {
      // Keep the earliest timestamp
      const existingTime = parseTimestamp(existing.timestamp);
      const newTime = parseTimestamp(f.timestamp);
      if (newTime !== null && (existingTime === null || newTime < existingTime)) {
        seen.set(key, { timestamp: f.timestamp, flag: titleCase(key) });
      }
    }
  }

  return Array.from(seen.values());
}
