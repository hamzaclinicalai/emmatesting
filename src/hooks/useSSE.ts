import { useEffect, useRef } from "react";
import type { SSEProgressEvent, SSETierResultEvent, CompleteResult } from "../types";

interface UseSSEOptions {
  url: string | null;
  onProgress?: (event: SSEProgressEvent) => void;
  onTierResult?: (event: SSETierResultEvent) => void;
  onComplete?: (result: CompleteResult) => void;
  onError?: (error: string) => void;
}

export function useSSE({ url, onProgress, onTierResult, onComplete, onError }: UseSSEOptions) {
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    if (!url) return;

    const es = new EventSource(url);
    esRef.current = es;

    es.addEventListener("progress", (e) => {
      try {
        const data: SSEProgressEvent = JSON.parse((e as MessageEvent).data);
        onProgress?.(data);
      } catch { /* ignore parse errors */ }
    });

    es.addEventListener("tier_result", (e) => {
      try {
        const data: SSETierResultEvent = JSON.parse((e as MessageEvent).data);
        onTierResult?.(data);
      } catch { /* ignore parse errors */ }
    });

    es.addEventListener("complete", (e) => {
      try {
        const data: CompleteResult = JSON.parse((e as MessageEvent).data);
        onComplete?.(data);
      } catch { /* ignore parse errors */ }
      es.close();
    });

    es.addEventListener("error", (e) => {
      // Server-sent error event (terminal) — close and report
      if ((e as MessageEvent).data) {
        try {
          const data = JSON.parse((e as MessageEvent).data);
          onError?.(data.error || "Unknown error");
        } catch {
          onError?.("Connection error");
        }
        es.close();
        return;
      }

      // Connection error — let EventSource auto-reconnect.
      // Only report if the browser has given up (CLOSED).
      if (es.readyState === EventSource.CLOSED) {
        onError?.("SSE connection lost");
      }
    });

    return () => {
      es.close();
      esRef.current = null;
    };
    // Re-establish connection when URL changes
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [url]);
}
