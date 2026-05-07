import { useCallback, useMemo } from "react";
import { AlertTriangle } from "lucide-react";
import type { PipelineState } from "../types";
import { computeBaseOffset } from "../utils/parseTimestamp";
import { NarrativeSummary } from "./NarrativeSummary";
import { QualityMetrics } from "./QualityMetrics";
import { CompartmentCompleteness } from "./CompartmentCompleteness";
import { StandardOfCare } from "./StandardOfCare";
import { CriticalViewOfSafety } from "./CriticalViewOfSafety";
import { FindingsTable } from "./FindingsTable";
import { InterventionsTable } from "./InterventionsTable";
import { MajorEvents } from "./MajorEvents";
import { SafetyFlags } from "./SafetyFlags";
import { NegativeFindings } from "./NegativeFindings";
import { ProcedureTimelineView } from "./ProcedureTimelineView";
import { VesselSurvey } from "./VesselSurvey";
import { VascularAccess } from "./VascularAccess";
import { CathLabQuality } from "./CathLabQuality";

interface Props {
  state: PipelineState;
  onSeek: (time: number) => void;
}

export function ReportContent({ state, onSeek }: Props) {
  if (!state.finalAnalysis) return null;

  const fa = state.finalAnalysis;

  // OSD timestamps (e.g. "11:38:00") are absolute clock times; compute the
  // base offset so we can convert to video-relative seconds before seeking.
  const baseOffset = useMemo(() => computeBaseOffset(fa), [fa]);
  const adjustedSeek = useCallback(
    (time: number) => onSeek(Math.max(0, time - baseOffset)),
    [onSeek, baseOffset],
  );

  const hasClinical =
    fa.safety_flags.length > 0 ||
    fa.findings.length > 0 ||
    fa.interventions.length > 0 ||
    (fa.major_events ?? []).length > 0 ||
    (fa.negative_findings ?? []).length > 0;


  return (
    <div className="report-content">
      <div className="ai-disclaimer">
        <div className="ai-disclaimer-header">
          <AlertTriangle size={14} />
          Important Notice: AI Generated Content
        </div>
        <p>
          This report has been generated using artificial intelligence technology. All findings, interpretations,
          and recommendations contained herein must be independently reviewed and verified by a qualified, licensed
          healthcare professional before any clinical decisions are made. This report is intended to assist, not
          replace, professional medical judgment and clinical expertise.
        </p>
      </div>

      <NarrativeSummary
        summary={fa.procedure_summary}
        findings={fa.findings}
        interventions={fa.interventions}
        safetyFlags={fa.safety_flags}
        qualityMetrics={fa.quality_metrics}
        timeline={fa.timeline}
        criticalViewOfSafety={fa.critical_view_of_safety}
        cathLabQuality={fa.cath_lab_quality}
      />

      {hasClinical && (
        <div className="report-group">
          <div className="report-group-label">Clinical Findings</div>
          <SafetyFlags flags={fa.safety_flags} onSeek={adjustedSeek} />
          <FindingsTable findings={fa.findings} onSeek={adjustedSeek} />
          <InterventionsTable interventions={fa.interventions} onSeek={adjustedSeek} />
          <MajorEvents events={fa.major_events ?? []} onSeek={adjustedSeek} />
          <NegativeFindings negativeFindings={fa.negative_findings ?? []} />
        </div>
      )}

      {fa.quality_metrics && (
        <QualityMetrics metrics={fa.quality_metrics} />
      )}
      {fa.cath_lab_quality && (
        <CathLabQuality metrics={fa.cath_lab_quality} />
      )}
      {fa.vessel_survey && (
        <VesselSurvey survey={fa.vessel_survey} />
      )}
      {fa.vascular_access && (
        <VascularAccess access={fa.vascular_access} />
      )}
      {(fa.critical_view_of_safety || fa.gallbladder_grading || fa.conversion_to_open || fa.cholangiogram_performed != null) && (
        <CriticalViewOfSafety
          cvs={fa.critical_view_of_safety}
          gallbladderGrading={fa.gallbladder_grading}
          conversionToOpen={fa.conversion_to_open}
          cholangiogramPerformed={fa.cholangiogram_performed}
        />
      )}
      {fa.compartment_completeness && (
        <CompartmentCompleteness compartments={fa.compartment_completeness} />
      )}
      {(fa.standard_of_care || fa.positioning || fa.perioperative) && (
        <StandardOfCare
          standardOfCare={fa.standard_of_care}
          positioning={fa.positioning}
          perioperative={fa.perioperative}
        />
      )}
      {fa.timeline && (
        <ProcedureTimelineView timeline={fa.timeline} onSeek={adjustedSeek} />
      )}
    </div>
  );
}
