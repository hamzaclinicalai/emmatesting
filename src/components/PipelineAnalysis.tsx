import { useReducer, useCallback, useRef, useState, useEffect } from "react";
import type {
  PipelineState,
  PipelineAction,
  TierProgress,
  SSEProgressEvent,
  SSETierResultEvent,
  CompleteResult,
  TierResult,
} from "../types";
import type { ArrivedAtMap } from "../utils/visibility";
import { getMaxEndOffset } from "../utils/visibility";
import { uploadLocalVideo, getSSEUrl } from "../api";
import { saveAnalysis } from "../db";
import { useSSE } from "../hooks/useSSE";
import { useVideoAutoPlay } from "../hooks/useVideoSync";
import { VideoPlayer, type VideoPlayerHandle } from "./VideoPlayer";
import { InitializingState } from "./ResultsPanel";
import { CurrentObservation, useLatestObservation } from "./CurrentObservation";
import { TabbedResults } from "./TabbedResults";
import { ReportContent } from "./ReportContent";
import { ExportButton } from "./ExportButton";
import { OpNoteModal } from "./OpNoteModal";
import { InstrumentsDetected } from "./InstrumentsDetected";
import { EquipmentInfo } from "./EquipmentInfo";
import { BillingCodes } from "./BillingCodes";
import { Video, Camera, MapPin, Wrench, Play, RefreshCw, FileText } from "lucide-react";
import logo from "../assets/logo.png";

export type { ArrivedAtMap };

const INITIAL_TIER_PROGRESS: TierProgress = {
  active: { done: 0, total: 0 },
  deep: { done: 0, total: 0 },
  short: { done: 0, total: 0 },
  long: { done: 0, total: 0 },
};

const INITIAL_STATE: PipelineState = {
  phase: "idle",
  jobId: null,
  uploadProgress: 0,
  tierProgress: INITIAL_TIER_PROGRESS,
  statusMessage: null,
  activeResults: [],
  deepResults: [],
  shortResults: [],
  longResults: [],
  finalAnalysis: null,
  tokenUsage: null,
  metadata: null,
  error: null,
};

function parseTierProgress(message: string): Partial<TierProgress> {
  const result: Partial<TierProgress> = {};
  const pattern = /([ADSL]):(\d+)\/(\d+)/g;
  let match;
  const tierMap: Record<string, keyof TierProgress> = {
    A: "active",
    D: "deep",
    S: "short",
    L: "long",
  };
  while ((match = pattern.exec(message)) !== null) {
    const tier = tierMap[match[1]];
    if (tier) {
      result[tier] = { done: parseInt(match[2]), total: parseInt(match[3]) };
    }
  }
  return result;
}

function addResult(results: TierResult[], newResult: TierResult): TierResult[] {
  const existing = results.findIndex((r) => r.window.index === newResult.window.index);
  if (existing >= 0) {
    const updated = [...results];
    updated[existing] = newResult;
    return updated;
  }
  return [...results, newResult].sort((a, b) => a.window.index - b.window.index);
}

function pipelineReducer(state: PipelineState, action: PipelineAction): PipelineState {
  switch (action.type) {
    case "START_UPLOAD":
      return {
        ...INITIAL_STATE,
        phase: "uploading",
        jobId: action.jobId,
      };

    case "UPLOAD_PROGRESS":
      return { ...state, uploadProgress: action.progress };

    case "SSE_PROGRESS": {
      const { phase, message } = action.event;
      const tierUpdates = parseTierProgress(message);
      const newTierProgress = { ...state.tierProgress };
      for (const [key, value] of Object.entries(tierUpdates)) {
        newTierProgress[key as keyof TierProgress] = value as TierProgress[keyof TierProgress];
      }

      let mappedPhase = state.phase;
      if (["processing", "active", "deep", "short", "long", "upload", "prepare"].includes(phase)) {
        mappedPhase = "processing";
      } else if (phase === "consolidation") {
        mappedPhase = "consolidation";
      } else if (phase === "verification") {
        mappedPhase = "verification";
      } else if (phase === "narrative") {
        mappedPhase = "narrative";
      }

      return { ...state, phase: mappedPhase as PipelineState["phase"], tierProgress: newTierProgress, statusMessage: action.event.message || null };
    }

    case "SSE_TIER_RESULT": {
      const { tier, result } = action.event;
      switch (tier) {
        case "active":
          return { ...state, activeResults: addResult(state.activeResults, result) };
        case "deep":
          return { ...state, deepResults: addResult(state.deepResults, result) };
        case "short":
          return { ...state, shortResults: addResult(state.shortResults, result) };
        case "long":
          return { ...state, longResults: addResult(state.longResults, result) };
        default:
          return state;
      }
    }

    case "SSE_COMPLETE":
      return {
        ...state,
        phase: "complete",
        activeResults: action.result.active_results,
        deepResults: action.result.deep_results,
        shortResults: action.result.short_results,
        longResults: action.result.long_results,
        finalAnalysis: action.result.final_analysis,
        tokenUsage: action.result.token_usage,
        metadata: action.result.metadata,
      };

    case "SSE_ERROR":
      return { ...state, phase: "error", error: action.error };

    case "RESET":
      return INITIAL_STATE;

    default:
      return state;
  }
}

const SYNTH_STEPS = ["consolidation", "verification", "narrative"] as const;
const SYNTH_LABELS: Record<string, string> = {
  consolidation: "Consolidating findings...",
  verification: "Verifying results...",
  narrative: "Writing report...",
};

function SynthesisBanner({ phase }: { phase: string }) {
  const currentIdx = SYNTH_STEPS.indexOf(phase as typeof SYNTH_STEPS[number]);
  return (
    <div className="synthesis-banner">
      <div className="synthesis-dots">
        {SYNTH_STEPS.map((_, i) => (
          <span
            key={i}
            className={`synthesis-dot${i < currentIdx ? " done" : i === currentIdx ? " active" : ""}`}
          />
        ))}
      </div>
      <span className="synthesis-label">{SYNTH_LABELS[phase] ?? "Generating report..."}</span>
    </div>
  );
}

interface Props {
  videoSrc: string | null;
  procedure: string;
  procedures: { value: string | null; label: string }[];
  onProcedureChange: (value: string) => void;
  backendStatus: "checking" | "connected" | "disconnected";
  onSelectVideo: () => Promise<string | null>;
}

export function PipelineAnalysis({ videoSrc, procedure, procedures, onProcedureChange, backendStatus, onSelectVideo }: Props) {
  const [state, dispatch] = useReducer(pipelineReducer, INITIAL_STATE);
  const videoPlayerRef = useRef<VideoPlayerHandle>(null);
  const jobIdRef = useRef<string | null>(null);
  const localVideoPathRef = useRef<string | null>(null);


  const arrivedAtMapRef = useRef<ArrivedAtMap>(new Map());
  const currentTimeRef = useRef(0);

  useEffect(() => {
    jobIdRef.current = state.jobId;
  }, [state.jobId]);

  const sseUrl =
    state.jobId && state.phase !== "idle" && state.phase !== "uploading" && state.phase !== "complete" && state.phase !== "error"
      ? getSSEUrl(state.jobId)
      : null;

  const onProgress = useCallback((event: SSEProgressEvent) => {
    dispatch({ type: "SSE_PROGRESS", event });
  }, []);

  const onTierResult = useCallback((event: SSETierResultEvent) => {
    const key = `${event.tier === "active" ? "A" : event.tier === "deep" ? "D" : event.tier === "short" ? "S" : "L"}-${event.index}`;
    arrivedAtMapRef.current.set(key, currentTimeRef.current);
    dispatch({ type: "SSE_TIER_RESULT", event });
  }, []);

  const onComplete = useCallback((result: CompleteResult) => {
    dispatch({ type: "SSE_COMPLETE", result });
    saveAnalysis(jobIdRef.current, result, localVideoPathRef.current).catch(console.error);
  }, []);

  const onError = useCallback((error: string) => {
    dispatch({ type: "SSE_ERROR", error });
  }, []);

  useSSE({ url: sseUrl, onProgress, onTierResult, onComplete, onError });

  // Track video element in state so effects re-trigger when it becomes available
  const [videoEl, setVideoEl] = useState<HTMLVideoElement | null>(null);
  useEffect(() => {
    const el = videoPlayerRef.current?.getVideoElement() ?? null;
    if (el !== videoEl) setVideoEl(el);
  });

  const hasResults =
    state.activeResults.length > 0 ||
    state.deepResults.length > 0 ||
    state.shortResults.length > 0 ||
    state.longResults.length > 0;
  const isProcessing =
    state.phase === "processing" ||
    state.phase === "consolidation" ||
    state.phase === "verification" ||
    state.phase === "narrative";

  const currentTime = useVideoAutoPlay(videoEl, hasResults, isProcessing);
  currentTimeRef.current = currentTime;

  const arrivedAtMap = arrivedAtMapRef.current;
  const maxEndOffset = getMaxEndOffset(state);
  const videoReachedEnd = currentTime >= maxEndOffset && maxEndOffset > 0;

  // videoFinished controls whether all results are ungated.
  // During live analysis: use live check (currentTime >= maxEndOffset) — NOT sticky,
  // because maxEndOffset grows as new results arrive and we don't want to prematurely
  // unlock all results when the video briefly passes the first few windows.
  // After completion: sticky — once the pipeline is done, always show everything,
  // even if the user seeks backward.
  const videoFinishedRef = useRef(false);
  if (state.phase === "complete") videoFinishedRef.current = true;
  if (state.phase === "idle") videoFinishedRef.current = false;
  const videoFinished = videoFinishedRef.current || (videoReachedEnd && !isProcessing);
  const latestObservation = useLatestObservation(state, currentTime, arrivedAtMap);

  const handleSeek = useCallback((time: number) => {
    videoPlayerRef.current?.seekTo(time);
  }, []);

  // Staged landing: select video first, then start analysis
  const [selectedPath, setSelectedPath] = useState<string | null>(null);
  const [opNoteOpen, setOpNoteOpen] = useState(false);
  const selectedFilename = selectedPath ? selectedPath.split(/[/\\]/).pop() ?? selectedPath : null;

  const handleSelectVideo = useCallback(async () => {
    const path = await onSelectVideo();
    if (path) setSelectedPath(path);
  }, [onSelectVideo]);

  const handleStartAnalysis = useCallback(async () => {
    if (!selectedPath || !procedure) return;

    localVideoPathRef.current = selectedPath;
    arrivedAtMapRef.current = new Map();
    dispatch({ type: "START_UPLOAD", jobId: "" });

    try {
      const result = await uploadLocalVideo(selectedPath, procedure, (progress) => {
        dispatch({ type: "UPLOAD_PROGRESS", progress });
      });
      dispatch({ type: "START_UPLOAD", jobId: result.job_id });
      dispatch({ type: "SSE_PROGRESS", event: { phase: "processing", current: 0, total: 0, message: "Starting analysis..." } });
    } catch (err) {
      dispatch({ type: "SSE_ERROR", error: err instanceof Error ? err.message : "Upload failed" });
    }
  }, [selectedPath, procedure]);

  // Determine layout phase
  const isIdle = state.phase === "idle";
  const isInitializing =
    !isIdle &&
    state.phase !== "complete" &&
    state.phase !== "error" &&
    !hasResults;
  const isAnalyzing = hasResults || state.phase === "complete";
  const isSynthesizing =
    (state.phase === "consolidation" ||
    state.phase === "verification" ||
    state.phase === "narrative") &&
    videoFinished;

  let contentClass = "content";
  if (isIdle || isInitializing) contentClass += " initializing";
  else if (isAnalyzing) contentClass += " analyzing";

  return (
    <div className={contentClass}>
      {/* Full-screen landing page when idle */}
      {isIdle && (
        <div className="landing-page">
          <div className="landing-content">
            <img src={logo} alt="EMMA" className="landing-logo" />
            <div className="landing-setup">
              {procedures.length > 1 && (
                <div className="landing-setup-field">
                  <label className="landing-field-label">Procedure</label>
                  <select
                    className="procedure-select landing-procedure-select"
                    value={procedure}
                    onChange={(e) => onProcedureChange(e.target.value)}
                  >
                    {procedures.map((p, i) => (
                      <option key={i} value={p.value ?? ""} disabled={p.value === null}>
                        {p.label}{p.value === null ? " (coming soon)" : ""}
                      </option>
                    ))}
                  </select>
                </div>
              )}
              <div className="landing-setup-field">
                <label className="landing-field-label">Source</label>
                <div className="landing-source-row">
                  <button
                    className={`landing-btn${selectedPath ? " landing-btn-selected" : " landing-btn-primary"}`}
                    onClick={handleSelectVideo}
                    disabled={backendStatus !== "connected"}
                  >
                    {selectedPath ? <RefreshCw size={16} /> : <Video size={16} />}
                    {selectedPath ? "Change" : "Select Video"}
                  </button>
                  <button
                    className="landing-btn landing-btn-secondary"
                    disabled
                  >
                    <Camera size={16} />
                    Camera
                  </button>
                </div>
              </div>
            </div>
            {selectedFilename && (
              <div className="landing-selected-file">{selectedFilename}</div>
            )}
            <button
              className="landing-btn landing-btn-start"
              onClick={handleStartAnalysis}
              disabled={!selectedPath || backendStatus !== "connected"}
            >
              <Play size={20} />
              Start Analysis
            </button>
          </div>
        </div>
      )}

      {/* Full-screen initializing state — replaces entire layout */}
      {isInitializing && (
        <div className="initializing-fullscreen">
          <InitializingState
            phase={state.phase}
            uploadProgress={state.uploadProgress}
            tierProgress={state.tierProgress}
            statusMessage={state.statusMessage}
          />
        </div>
      )}

      {/* LEFT COLUMN — sticky video (v1 ThreeColumnLayout pattern) */}
      {!isIdle && (
        <div className={`video-column${isInitializing ? " video-column-hidden" : ""}`}>
          <div className="video-column-sticky">
            <VideoPlayer
              ref={videoPlayerRef}
              videoSrc={videoSrc}
              backendStatus={backendStatus}
              enableFrameAnalysis={false}
            />
          </div>
          {state.finalAnalysis && videoFinished ? (
            <div className="video-sidebar-reference">
              <InstrumentsDetected instruments={state.finalAnalysis.instruments_detected ?? []} />
              {state.finalAnalysis.equipment && (
                <EquipmentInfo equipment={state.finalAnalysis.equipment} />
              )}
              {(state.finalAnalysis.cpt_codes.length > 0 || state.finalAnalysis.icd_codes.length > 0) && (
                <BillingCodes
                  cptCodes={state.finalAnalysis.cpt_codes}
                  icdCodes={state.finalAnalysis.icd_codes}
                />
              )}
            </div>
          ) : (
            <>
              <CurrentObservation state={state} currentTime={currentTime} arrivedAtMap={arrivedAtMap} onSeek={handleSeek} />
              <div className="video-context">
                <div className="video-context-row">
                  <div className="video-context-cell">
                    <div className="video-context-label">
                      <MapPin size={11} />
                      Location
                    </div>
                    {latestObservation?.result.anatomical_location ? (
                      <span className="tier-card-tag tier-card-tag-location">{latestObservation.result.anatomical_location}</span>
                    ) : (
                      <span className="video-context-empty">Waiting for data...</span>
                    )}
                  </div>
                  <div className="video-context-divider" />
                  <div className="video-context-cell">
                    <div className="video-context-label">
                      <Wrench size={11} />
                      Instruments
                    </div>
                    {latestObservation?.result.instruments_detected && latestObservation.result.instruments_detected.length > 0 ? (
                      <div className="video-meta-tags">
                        {latestObservation.result.instruments_detected.map((inst) => (
                          <span key={inst} className="tier-card-tag tier-card-tag-instrument">{inst}</span>
                        ))}
                      </div>
                    ) : (
                      <span className="video-context-empty">Waiting for data...</span>
                    )}
                  </div>
                </div>
              </div>
            </>
          )}
        </div>
      )}

      {/* RIGHT COLUMN — scrollable results */}
      {!isIdle && !isInitializing && (
        <div className="pipeline-right">
          {isSynthesizing && <SynthesisBanner phase={state.phase} />}
          {state.finalAnalysis && videoFinished && (
            <>
              <div className="report-header-bar">
                <span className="report-header-title">Report</span>
                <div className="report-header-actions">
                  <button
                    className="opnote-trigger-btn"
                    onClick={() => setOpNoteOpen(true)}
                  >
                    <FileText size={13} />
                    Op Note
                  </button>
                  <ExportButton
                    data={state.finalAnalysis}
                    procedureName={state.metadata?.procedure_type ?? procedure}
                    tierResults={{
                      active: state.activeResults,
                      deep: state.deepResults,
                      short: state.shortResults,
                      long: state.longResults,
                    }}
                  />
                </div>
              </div>
              {opNoteOpen && (
                <OpNoteModal
                  data={state.finalAnalysis}
                  procedureName={state.metadata?.procedure_type ?? procedure}
                  onClose={() => setOpNoteOpen(false)}
                />
              )}
              <ReportContent state={state} onSeek={handleSeek} />
            </>
          )}
          <TabbedResults state={state} currentTime={currentTime} onSeek={handleSeek} arrivedAtMap={arrivedAtMap} videoFinished={videoFinished} />
        </div>
      )}
    </div>
  );
}
