import Database from "@tauri-apps/plugin-sql";
import type { CompleteResult } from "./types";

export interface AnalysisSummary {
  id: string;
  job_id: string | null;
  video_filename: string;
  procedure_type: string;
  duration_seconds: number;
  analyzed_at: string;
  video_path: string | null;
  finding_count: number;
  safety_flag_count: number;
}

let dbInstance: Database | null = null;

async function getDb(): Promise<Database> {
  if (!dbInstance) {
    dbInstance = await Database.load("sqlite:emma.db");
  }
  return dbInstance;
}

export async function saveAnalysis(
  jobId: string | null,
  result: CompleteResult,
  localVideoPath?: string | null,
): Promise<string> {
  const db = await getDb();
  const id = crypto.randomUUID();
  const meta = result.metadata;
  const videoFilename = meta.video_path
    ? meta.video_path.split("/").pop() ?? meta.video_path
    : "unknown";
  const findingCount = result.final_analysis.findings.length;
  const safetyFlagCount = result.final_analysis.safety_flags.length;

  await db.execute(
    `INSERT INTO analyses (id, job_id, video_filename, procedure_type, duration_seconds, analyzed_at, video_path, finding_count, safety_flag_count, complete_result)
     VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)`,
    [
      id,
      jobId,
      videoFilename,
      meta.procedure_type,
      meta.duration_seconds,
      new Date().toISOString(),
      localVideoPath ?? meta.video_path,
      findingCount,
      safetyFlagCount,
      JSON.stringify(result),
    ]
  );

  return id;
}

export async function listAnalyses(): Promise<AnalysisSummary[]> {
  const db = await getDb();
  return await db.select<AnalysisSummary[]>(
    `SELECT id, job_id, video_filename, procedure_type, duration_seconds, analyzed_at, video_path, finding_count, safety_flag_count
     FROM analyses ORDER BY analyzed_at DESC`
  );
}

export async function loadAnalysis(id: string): Promise<CompleteResult> {
  const db = await getDb();
  const rows = await db.select<{ complete_result: string }[]>(
    "SELECT complete_result FROM analyses WHERE id = $1",
    [id]
  );
  if (rows.length === 0) throw new Error("Analysis not found");
  return JSON.parse(rows[0].complete_result) as CompleteResult;
}

export async function deleteAnalysis(id: string): Promise<void> {
  const db = await getDb();
  await db.execute("DELETE FROM analyses WHERE id = $1", [id]);
}
