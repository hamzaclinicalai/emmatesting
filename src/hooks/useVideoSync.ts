import { useEffect, useRef, useState } from "react";

/**
 * Auto-plays the video when analysis starts (first result arrives),
 * then lets it play smoothly without seeking.
 * Also exposes currentTime updated at ~30fps while playing.
 *
 * Accepts the video element directly (not a ref) so React can
 * re-trigger effects when the element becomes available.
 */
export function useVideoAutoPlay(
  videoEl: HTMLVideoElement | null,
  hasResults: boolean,
  isProcessing: boolean,
): number {
  const hasStartedRef = useRef(false);
  const [currentTime, setCurrentTime] = useState(0);
  const rafRef = useRef<number>(0);

  // Auto-play when first result arrives
  useEffect(() => {
    if (!videoEl || hasStartedRef.current) return;

    if (hasResults && isProcessing) {
      hasStartedRef.current = true;
      videoEl.currentTime = 0;
      videoEl.play().catch(() => {
        // Autoplay blocked — user will need to click play manually
      });
    }
  }, [videoEl, hasResults, isProcessing]);

  // Reset when analysis resets
  useEffect(() => {
    if (!isProcessing && !hasResults) {
      hasStartedRef.current = false;
    }
  }, [isProcessing, hasResults]);

  // Track currentTime with rAF while playing
  useEffect(() => {
    if (!videoEl) return;

    const tick = () => {
      setCurrentTime(videoEl.currentTime);
      rafRef.current = requestAnimationFrame(tick);
    };

    const onPlay = () => {
      rafRef.current = requestAnimationFrame(tick);
    };

    const onPause = () => {
      cancelAnimationFrame(rafRef.current);
      setCurrentTime(videoEl.currentTime);
    };

    const onSeeked = () => setCurrentTime(videoEl.currentTime);

    // If already playing, start tracking
    if (!videoEl.paused) {
      rafRef.current = requestAnimationFrame(tick);
    }

    videoEl.addEventListener("play", onPlay);
    videoEl.addEventListener("pause", onPause);
    videoEl.addEventListener("seeked", onSeeked);

    return () => {
      cancelAnimationFrame(rafRef.current);
      videoEl.removeEventListener("play", onPlay);
      videoEl.removeEventListener("pause", onPause);
      videoEl.removeEventListener("seeked", onSeeked);
    };
  }, [videoEl]);

  return currentTime;
}

/**
 * @deprecated Use useVideoAutoPlay instead
 */
export function useVideoSync(
  _videoRef: React.RefObject<HTMLVideoElement | null>,
  _activeResults: unknown[],
  _deepResults: unknown[],
) {
  // No-op — kept for backwards compatibility during migration
}
