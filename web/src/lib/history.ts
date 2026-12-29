import type { Overview, Severity } from "./overview";
import { getSupabase, isSupabaseConfigured } from "./supabase";

const BUCKET = "logs";
const MAX_FILE_NAME_LENGTH = 255;
const INVALID_ID = "22P02";
const SUMMARY_COLUMNS = "id, file_name, file_path, lines_read, incident_count, alert_count, severity, created_at";

export const HISTORY_LIMIT = 100;

export interface AnalysisSummary {
  id: string;
  file_name: string;
  file_path: string;
  lines_read: number;
  incident_count: number;
  alert_count: number;
  severity: Severity | null;
  created_at: string;
}

export interface SavedAnalysis extends AnalysisSummary {
  result: Overview;
}

async function getUserId(): Promise<string | undefined> {
  if (!isSupabaseConfigured) return undefined;
  const { data } = await getSupabase().auth.getSession();
  return data.session?.user.id;
}

/** Saves the log and its result for a logged-in user. Returns the new id, or undefined for a visitor. */
export async function saveAnalysis(file: File, overview: Overview): Promise<string | undefined> {
  const userId = await getUserId();
  if (!userId) return undefined;

  const id = crypto.randomUUID();
  const path = `${userId}/${id}.log`;
  const storage = getSupabase().storage.from(BUCKET);
  const upload = await storage.upload(path, new Blob([file], { type: "text/plain" }), { contentType: "text/plain" });
  if (upload.error) throw new Error("The log could not be saved.");

  const { error } = await getSupabase()
    .from("analyses")
    .insert({
      id,
      file_name: file.name.slice(0, MAX_FILE_NAME_LENGTH),
      lines_read: overview.lines_read,
      incident_count: overview.incidents.length,
      alert_count: overview.alert_count,
      severity: overview.incidents.at(0)?.severity ?? null,
      result: overview,
    });
  if (error) {
    await storage.remove([path]);
    throw new Error("The result could not be saved.");
  }
  return id;
}

export async function listAnalyses(): Promise<AnalysisSummary[]> {
  const { data, error } = await getSupabase()
    .from("analyses")
    .select(SUMMARY_COLUMNS)
    .order("created_at", { ascending: false })
    .limit(HISTORY_LIMIT);
  if (error) throw new Error("Your history could not be loaded.");
  return data as AnalysisSummary[];
}

export async function getAnalysis(id: string): Promise<SavedAnalysis> {
  const { data, error } = await getSupabase()
    .from("analyses")
    .select(`${SUMMARY_COLUMNS}, result`)
    .eq("id", id)
    .maybeSingle();
  if (error && error.code !== INVALID_ID) throw new Error("This file could not be loaded.");
  if (!data) throw new Error("This file is not in your history.");
  return data as SavedAnalysis;
}

export async function deleteAnalysis({ id, file_path }: AnalysisSummary) {
  const file = await getSupabase().storage.from(BUCKET).remove([file_path]);
  if (file.error) throw new Error("The file could not be deleted.");
  const { error } = await getSupabase().from("analyses").delete().eq("id", id);
  if (error) throw new Error("The file could not be deleted.");
}

export async function downloadLog({ file_name, file_path }: AnalysisSummary) {
  const { data, error } = await getSupabase().storage.from(BUCKET).download(file_path);
  if (error) throw new Error("The log could not be downloaded.");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(data);
  link.download = file_name;
  link.click();
  URL.revokeObjectURL(link.href);
}
