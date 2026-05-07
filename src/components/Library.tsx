import { useState, useEffect, useCallback, useRef } from "react";
import { BookOpen, ArrowLeft, Trash2, Clock, AlertTriangle, Search as SearchIcon, FileText } from "lucide-react";
import { convertFileSrc } from "@tauri-apps/api/core";
import { listAnalyses, loadAnalysis, deleteAnalysis } from "../db";
import type { AnalysisSummary } from "../db";
import type { PipelineState, TierProgress } from "../types";
import type { ArrivedAtMap } from "../utils/visibility";
import { VideoPlayer, type VideoPlayerHandle } from "./VideoPlayer";
import { InstrumentsDetected } from "./InstrumentsDetected";
import { EquipmentInfo } from "./EquipmentInfo";
import { BillingCodes } from "./BillingCodes";
import { ReportContent } from "./ReportContent";
import { TabbedResults } from "./TabbedResults";
import { ExportButton } from "./ExportButton";
import { OpNoteModal } from "./OpNoteModal";

const EMPTY_ARRIVED_AT: ArrivedAtMap = new Map();

function formatDuration(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.round(seconds % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

function formatDate(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

const EMPTY_TIER_PROGRESS: TierProgress = {
  active: { done: 0, total: 0 },
  deep: { done: 0, total: 0 },
  short: { done: 0, total: 0 },
  long: { done: 0, total: 0 },
};

export function Library() {
  const [analyses, setAnalyses] = useState<AnalysisSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [detailId, setDetailId] = useState<string | null>(null);
  const [detailState, setDetailState] = useState<PipelineState | null>(null);
  const [detailFilename, setDetailFilename] = useState<string>("");
  const [detailVideoPath, setDetailVideoPath] = useState<string | null>(null);
  const [opNoteOpen, setOpNoteOpen] = useState(false);
  const videoPlayerRef = useRef<VideoPlayerHandle>(null);

  const refresh = useCallback(() => {
    setLoading(true);
    listAnalyses()
      .then(setAnalyses)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const handleSeek = useCallback((time: number) => {
    videoPlayerRef.current?.seekTo(time);
  }, []);

  async function handleOpen(row: AnalysisSummary) {
    const result = await loadAnalysis(row.id);
    const state: PipelineState = {
      phase: "complete",
      jobId: row.job_id,
      uploadProgress: 100,
      tierProgress: EMPTY_TIER_PROGRESS,
      activeResults: result.active_results,
      deepResults: result.deep_results,
      shortResults: result.short_results,
      longResults: result.long_results,
      finalAnalysis: result.final_analysis,
      tokenUsage: result.token_usage,
      metadata: result.metadata,
      statusMessage: null,
      error: null,
    };
    setDetailState(state);
    setDetailFilename(row.video_filename);
    setDetailVideoPath(row.video_path);
    setDetailId(row.id);
  }

  async function handleDelete(id: string, e: React.MouseEvent) {
    e.stopPropagation();
    await deleteAnalysis(id);
    setAnalyses((prev) => prev.filter((a) => a.id !== id));
  }

  function handleBack() {
    setDetailId(null);
    setDetailState(null);
    setDetailFilename("");
    setDetailVideoPath(null);
  }

  // Detail view — side-by-side with video
  if (detailId && detailState) {
    const videoSrc = detailVideoPath ? convertFileSrc(detailVideoPath) : null;

    return (
      <div className="library">
        <div className="library-detail-header">
          <button className="library-back-btn" onClick={handleBack}>
            <ArrowLeft size={14} />
            Back to Library
          </button>
          <span className="library-detail-title">{detailFilename}</span>
          {detailState.finalAnalysis && (
            <div className="report-header-actions">
              <button
                className="opnote-trigger-btn"
                onClick={() => setOpNoteOpen(true)}
              >
                <FileText size={13} />
                Op Note
              </button>
              <ExportButton
                data={detailState.finalAnalysis}
                procedureName={detailState.metadata?.procedure_type}
                tierResults={{
                  active: detailState.activeResults,
                  deep: detailState.deepResults,
                  short: detailState.shortResults,
                  long: detailState.longResults,
                }}
              />
              {opNoteOpen && (
                <OpNoteModal
                  data={detailState.finalAnalysis}
                  procedureName={detailState.metadata?.procedure_type}
                  onClose={() => setOpNoteOpen(false)}
                />
              )}
            </div>
          )}
        </div>
        <div className="library-detail-split">
          <div className="video-column">
            <div className="video-column-sticky">
              <VideoPlayer
                ref={videoPlayerRef}
                videoSrc={videoSrc}
                backendStatus="disconnected"
              />
            </div>
            {detailState.finalAnalysis && (
              <div className="video-sidebar-reference">
                <InstrumentsDetected instruments={detailState.finalAnalysis.instruments_detected ?? []} />
                {detailState.finalAnalysis.equipment && (
                  <EquipmentInfo equipment={detailState.finalAnalysis.equipment} />
                )}
                {(detailState.finalAnalysis.cpt_codes.length > 0 || detailState.finalAnalysis.icd_codes.length > 0) && (
                  <BillingCodes
                    cptCodes={detailState.finalAnalysis.cpt_codes}
                    icdCodes={detailState.finalAnalysis.icd_codes}
                  />
                )}
              </div>
            )}
          </div>
          <div className="pipeline-right">
            <ReportContent state={detailState} onSeek={handleSeek} />
            <TabbedResults state={detailState} currentTime={Infinity} onSeek={handleSeek} arrivedAtMap={EMPTY_ARRIVED_AT} videoFinished={true} />
          </div>
        </div>
      </div>
    );
  }

  // List view
  return (
    <div className="library">
      <div className="library-header">
        <BookOpen size={18} />
        <h2>Library</h2>
        <span className="library-count">{analyses.length} analyses</span>
      </div>

      {loading ? (
        <div className="library-empty">
          <Clock size={20} />
          <p>Loading...</p>
        </div>
      ) : analyses.length === 0 ? (
        <div className="library-empty">
          <SearchIcon size={20} />
          <p>No past analyses yet. Complete an analysis to see it here.</p>
        </div>
      ) : (
        <div className="library-list">
          {analyses.map((row) => (
            <button
              key={row.id}
              className="library-row"
              onClick={() => handleOpen(row)}
            >
              <div className="library-row-main">
                <span className="library-row-filename">{row.video_filename}</span>
                <span className="library-row-procedure">{row.procedure_type}</span>
              </div>
              <div className="library-row-stats">
                <span className="library-row-duration">
                  <Clock size={12} />
                  {formatDuration(row.duration_seconds)}
                </span>
                <span className="library-row-findings">
                  {row.finding_count} finding{row.finding_count !== 1 ? "s" : ""}
                </span>
                {row.safety_flag_count > 0 && (
                  <span className="library-row-safety">
                    <AlertTriangle size={12} />
                    {row.safety_flag_count}
                  </span>
                )}
              </div>
              <div className="library-row-date">{formatDate(row.analyzed_at)}</div>
              <button
                className="library-row-delete"
                onClick={(e) => handleDelete(row.id, e)}
                title="Delete analysis"
              >
                <Trash2 size={14} />
              </button>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
