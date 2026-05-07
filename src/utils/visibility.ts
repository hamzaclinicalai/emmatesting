import type { TierResult, PipelineState } from "../types";

export type ArrivedAtMap = Map<string, number>;

/**
 * Determine if a tier result should be visible based on time-gating rules.
 * A result is visible once the viewer has watched past its window's end_offset.
 *
 * The arrivedAtMap param is kept for API compatibility but no longer used for
 * catch-up gating — that approach leaked future results when backend processing
 * delays caused batches of results to arrive after the video had advanced.
 */
export function isResultVisible(
  _tier: string,
  result: TierResult,
  currentTime: number,
  _arrivedAtMap: ArrivedAtMap,
): boolean {
  return currentTime >= result.window.end_offset;
}

/**
 * Returns the maximum end_offset across all tier results.
 * This represents the furthest point of analyzed content — used as the
 * threshold for determining when the video has played past all results.
 * Returns 0 when no results exist (so currentTime(0) >= 0 is true for library view).
 */
export function getMaxEndOffset(state: PipelineState): number {
  let max = 0;
  for (const results of [state.activeResults, state.deepResults, state.shortResults, state.longResults]) {
    for (const r of results) {
      if (r.window.end_offset > max) max = r.window.end_offset;
    }
  }
  return max;
}

export function formatWindow(start: number, end: number): string {
  const fmt = (s: number) => {
    const m = Math.floor(s / 60);
    const sec = Math.floor(s % 60);
    return `${m}:${sec.toString().padStart(2, "0")}`;
  };
  return `${fmt(start)} – ${fmt(end)}`;
}
