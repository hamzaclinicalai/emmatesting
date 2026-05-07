import { forwardRef, useRef, useImperativeHandle, useCallback, useEffect } from "react";
import type { FrameStats, FrameAnalysisResult } from "../types";
import { API_URL } from "../api";

const FRAME_INTERVAL_MS = 500;

export interface VideoPlayerHandle {
  seekTo: (time: number) => void;
  getVideoElement: () => HTMLVideoElement | null;
}

interface Props {
  videoSrc: string | null;
  backendStatus: "checking" | "connected" | "disconnected";
  onStats?: (stats: FrameStats) => void;
  onAnalysis?: (result: FrameAnalysisResult) => void;
  enableFrameAnalysis?: boolean;
}

export const VideoPlayer = forwardRef<VideoPlayerHandle, Props>(
  ({ videoSrc, backendStatus, onStats, onAnalysis, enableFrameAnalysis = false }, ref) => {
    const videoRef = useRef<HTMLVideoElement>(null);
    const canvasRef = useRef<HTMLCanvasElement>(null);
    const ctxRef = useRef<CanvasRenderingContext2D | null>(null);
    const frameCountRef = useRef(0);
    const pendingAnalysis = useRef(false);

    useImperativeHandle(ref, () => ({
      seekTo: (time: number) => {
        if (videoRef.current) {
          videoRef.current.currentTime = time;
        }
      },
      getVideoElement: () => videoRef.current,
    }));

    const analyzeFrame = useCallback(async (canvas: HTMLCanvasElement) => {
      if (pendingAnalysis.current || backendStatus !== "connected") return;
      pendingAnalysis.current = true;

      try {
        const blob = await new Promise<Blob | null>((resolve) =>
          canvas.toBlob(resolve, "image/jpeg", 0.8)
        );
        if (!blob) return;

        const formData = new FormData();
        formData.append("file", blob, "frame.jpg");

        const resp = await fetch(`${API_URL}/analyze/frame`, {
          method: "POST",
          body: formData,
        });

        if (resp.ok) {
          const result: FrameAnalysisResult = await resp.json();
          onAnalysis?.(result);
        }
      } catch {
        // Backend unavailable
      } finally {
        pendingAnalysis.current = false;
      }
    }, [backendStatus, onAnalysis]);

    const processFrame = useCallback(() => {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      if (!video || !canvas || video.paused || video.ended) return;

      if (!ctxRef.current) {
        ctxRef.current = canvas.getContext("2d", { willReadFrequently: true });
      }
      const ctx = ctxRef.current;
      if (!ctx) return;

      if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
      }

      ctx.drawImage(video, 0, 0);

      // Pixel stats
      const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
      const data = imageData.data;
      let totalR = 0, totalG = 0, totalB = 0;
      let sampleCount = 0;
      for (let i = 0; i < data.length; i += 16) {
        totalR += data[i];
        totalG += data[i + 1];
        totalB += data[i + 2];
        sampleCount++;
      }

      if (sampleCount > 0) {
        const avgR = totalR / sampleCount;
        const avgG = totalG / sampleCount;
        const avgB = totalB / sampleCount;
        frameCountRef.current++;
        onStats?.({
          frameNumber: frameCountRef.current,
          timestamp: video.currentTime,
          width: video.videoWidth,
          height: video.videoHeight,
          avgBrightness: (avgR + avgG + avgB) / 3,
          avgR,
          avgG,
          avgB,
        });
      }

      if (enableFrameAnalysis) {
        analyzeFrame(canvas);
      }
    }, [analyzeFrame, enableFrameAnalysis, onStats]);

    // Throttled interval instead of per-frame callback
    const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

    useEffect(() => {
      const video = videoRef.current;
      if (!video) return;

      const start = () => {
        if (intervalRef.current) return;
        intervalRef.current = setInterval(processFrame, FRAME_INTERVAL_MS);
      };

      const stop = () => {
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
          intervalRef.current = null;
        }
      };

      video.addEventListener("play", start);
      video.addEventListener("pause", stop);
      video.addEventListener("ended", stop);

      // If already playing, start immediately
      if (!video.paused) start();

      return () => {
        stop();
        video.removeEventListener("play", start);
        video.removeEventListener("pause", stop);
        video.removeEventListener("ended", stop);
      };
    }, [processFrame, videoSrc]);

    // Reset frame count on video change
    useEffect(() => {
      frameCountRef.current = 0;
    }, [videoSrc]);

    return (
      <div className="video-panel">
        {videoSrc ? (
          <div className="video-container">
            <video ref={videoRef} src={videoSrc} controls className="video-player" />
          </div>
        ) : (
          <div className="video-placeholder">
            <p>No video selected</p>
          </div>
        )}
        <canvas ref={canvasRef} style={{ display: "none" }} />
      </div>
    );
  }
);

VideoPlayer.displayName = "VideoPlayer";
