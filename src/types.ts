// === Existing frame analysis types (moved from App.tsx) ===

export interface FrameStats {
  frameNumber: number;
  timestamp: number;
  width: number;
  height: number;
  avgBrightness: number;
  avgR: number;
  avgG: number;
  avgB: number;
}

export interface Detection {
  label: string;
  confidence: number;
  bbox: [number, number, number, number]; // [x1, y1, x2, y2] normalized 0-1
}

export interface Phase {
  phase: string;
  phase_id: number;
  confidence: number;
}

export interface TextRegion {
  text: string;
  confidence: number;
  bbox: [number, number, number, number];
}

export interface FrameAnalysisResult {
  detections: Detection[];
  phase: Phase;
  text: TextRegion[];
}

// === LTSM pipeline types ===

export interface LTSMWindow {
  start_offset: number;
  end_offset: number;
  index: number;
}

export interface BillingCode {
  code: string;
  description?: string;
  justification: string;
}

export interface TierResult {
  window: LTSMWindow;
  segment_analysis: string;
  primary_activity: string;
  anatomical_location: string;
  instruments_detected: string[];
  safety_flags: string[];
  brief_event?: string;
  icd_codes?: BillingCode[];
  cpt_codes?: BillingCode[];
  deep_results_count?: number;
  short_results_count?: number;
}

export interface SafetyFlag {
  timestamp: string;
  flag: string;
}

export interface Finding {
  id?: string;
  finding_id?: string;
  lesion_id?: string;
  location?: string | { segment?: string };
  description?: string;
  classification?: string;
  outerbridge_grade?: string;
  paris_classification?: string;
  size?: string;
  timestamp?: string;
  verified?: boolean;
  source?: string;
  // Angiography
  vessel?: string;
  stenosis_percent?: number;
  acc_aha_type?: string;
  timi_flow?: number;
  calcification?: string;
  thrombus_grade?: number;
  morphology?: string;
  projections_assessed?: string[];
  // Endoscopy detail
  nice_type?: string;
  jnet_type?: string;
  size_mm?: number;
}

export interface Intervention {
  technique?: string | { type?: string };
  finding_id?: string;
  lesion_id?: string;
  instruments?: string[];
  timestamp_start?: string;
  timestamp_end?: string;
  details?: string;
  verified?: boolean;
  // Angiography
  device?: string;
  timi_flow_pre?: number;
  timi_flow_post?: number;
  // Endoscopy
  samples_count?: number;
  bleeding_severity?: string;
  biopsy_type?: string;
  // Cholecystectomy
  structure?: string;
  clip_count?: number;
}

export interface Reconciliation {
  verified_findings: number;
  verified_interventions: number;
  missed_findings: number;
  rejections: Array<{ reason?: string; description?: string }>;
}

export interface MajorEvent {
  timestamp: string;
  description: string;
}

// === Quality metrics (endoscopy) ===

export interface BowelPrep {
  overall?: string;
  right_colon?: number;
  transverse_colon?: number;
  left_colon?: number;
  total_score?: number;
}

export interface ExamCompleteness {
  cecum_reached?: boolean;
  terminal_ileum_intubated?: boolean;
  landmarks_seen?: string[];
  retroflexion_performed?: boolean;
}

export interface QualityMetrics {
  bowel_prep?: BowelPrep;
  exam_completeness?: ExamCompleteness;
  withdrawal_time_seconds?: number;
  total_polyp_count?: number;
}

// === Equipment (endoscopy) ===

export interface ScopeInfo {
  model?: string;
  serial?: string;
}

export interface ImagingAnalytics {
  modes_used?: string[];
  mode_durations_seconds?: Record<string, number>;
  mode_switches?: number;
  nbi_utilization_percent?: number;
}

export interface Equipment {
  scope?: ScopeInfo;
  imaging_analytics?: ImagingAnalytics;
  imaging_modes_used?: string[];
  features_observed?: string[];
}

// === Procedure timeline (endoscopy) ===

export interface TimelineLandmark {
  name: string;
  timestamp: string;
  phase?: string;
}

export interface ProcedureTimeline {
  procedure_start?: string;
  cecum_reached?: string;
  withdrawal_start?: string;
  procedure_end?: string;
  landmarks?: TimelineLandmark[];
}

// === Cholecystectomy-specific ===

export interface CriticalViewOfSafety {
  calot_triangle_cleared?: boolean;
  two_structures_identified?: boolean;
  lower_third_separated?: boolean;
  doublet_view_documented?: boolean;
  cvs_achieved?: boolean;
  notes?: string;
}

export interface GallbladderGrading {
  parkland_grade?: number; // 1-5
  inflammation_severity?: string;
  adhesion_severity?: string;
}

// === Angiography-specific ===

export interface VesselSurvey {
  vessels_interrogated?: string[];
  dominance?: string;
  projections_used?: string[];
  collaterals_observed?: string;
  survey_complete?: boolean;
}

export interface VascularAccess {
  access_site?: string;
  sheath_size?: string;
  guide_catheter?: string;
  diagnostic_catheters?: string[];
}

export interface CathLabQualityMetrics {
  fluoroscopy_time?: string;
  fluoroscopy_time_estimate?: string;
  contrast_volume?: string;
  contrast_observations?: string;
  cine_runs_count?: number;
  radiation_dose?: string;
  radiation_dose_reading?: string;
}

// === Ortho-specific ===

export interface CompartmentStatus {
  inspected: boolean;
  confidence: "high" | "medium" | "low";
}

export type CompartmentCompleteness = Record<string, boolean | CompartmentStatus>;

export interface StandardOfCare {
  all_compartments_inspected?: boolean;
  all_compartments_inspected_justification?: string;
  diagnostic_before_intervention?: boolean;
  diagnostic_before_intervention_justification?: string;
  all_pathology_addressed?: boolean;
  all_pathology_addressed_justification?: string;
}

export interface Positioning {
  patient_position?: string;
  extremity_setup?: string;
  tourniquet?: string;
}

export interface Perioperative {
  tourniquet_time_estimate?: string;
  ebl_estimate?: string;
  procedure_start?: string;
  procedure_end?: string;
}

export interface FinalAnalysis {
  procedure_summary: string;
  findings: Finding[];
  lesions?: Finding[];
  interventions: Intervention[];
  major_events?: MajorEvent[];
  instruments_detected?: string[];
  safety_flags: SafetyFlag[];
  negative_findings?: string[];
  quality_metrics?: QualityMetrics;
  equipment?: Equipment;
  timeline?: ProcedureTimeline;
  compartment_completeness?: CompartmentCompleteness;
  standard_of_care?: StandardOfCare;
  positioning?: Positioning;
  perioperative?: Perioperative;
  critical_view_of_safety?: CriticalViewOfSafety;
  gallbladder_grading?: GallbladderGrading;
  // Angiography
  vessel_survey?: VesselSurvey;
  vascular_access?: VascularAccess;
  cath_lab_quality?: CathLabQualityMetrics;
  conversion_to_open?: { converted: boolean; reason?: string };
  cholangiogram_performed?: boolean;
  billing_codes?: Record<string, unknown>;
  icd_codes: BillingCode[];
  cpt_codes: BillingCode[];
  reconciliation: Reconciliation;
}

export interface TokenUsage {
  input_tokens: number;
  output_tokens: number;
  thinking_tokens: number;
  response_tokens: number;
  total_cost: number;
  call_count: number;
  model_breakdown?: Record<string, unknown>;
  tier_breakdown?: Record<string, unknown>;
  tier_costs?: Record<string, number>;
}

export interface AnalysisMetadata {
  video_path: string;
  duration_seconds: number;
  processing_mode: string;
  procedure_type: string;
  timestamp: string;
}

export interface CompleteResult {
  active_results: TierResult[];
  deep_results: TierResult[];
  short_results: TierResult[];
  long_results: TierResult[];
  final_analysis: FinalAnalysis;
  token_usage: TokenUsage;
  metadata: AnalysisMetadata;
}

// === SSE event types ===

export interface SSEProgressEvent {
  phase: string;
  current: number;
  total: number;
  message: string;
}

export interface SSETierResultEvent {
  tier: string;
  index: number;
  result: TierResult;
}

// === Pipeline state management ===

export interface TierProgress {
  active: { done: number; total: number };
  deep: { done: number; total: number };
  short: { done: number; total: number };
  long: { done: number; total: number };
}

export interface PipelineState {
  phase:
    | "idle"
    | "uploading"
    | "processing"
    | "consolidation"
    | "verification"
    | "narrative"
    | "complete"
    | "error";
  jobId: string | null;
  uploadProgress: number;
  tierProgress: TierProgress;
  statusMessage: string | null;
  activeResults: TierResult[];
  deepResults: TierResult[];
  shortResults: TierResult[];
  longResults: TierResult[];
  finalAnalysis: FinalAnalysis | null;
  tokenUsage: TokenUsage | null;
  metadata: AnalysisMetadata | null;
  error: string | null;
}

export type PipelineAction =
  | { type: "START_UPLOAD"; jobId: string }
  | { type: "UPLOAD_PROGRESS"; progress: number }
  | { type: "SSE_PROGRESS"; event: SSEProgressEvent }
  | { type: "SSE_TIER_RESULT"; event: SSETierResultEvent }
  | { type: "SSE_COMPLETE"; result: CompleteResult }
  | { type: "SSE_ERROR"; error: string }
  | { type: "RESET" };
