import { MAX_LOG_MEGABYTES, type Overview } from "./overview";

export async function analyseLog(file: File): Promise<Overview> {
  if (file.size > MAX_LOG_MEGABYTES * 1024 * 1024) {
    throw new Error(`This file is larger than ${MAX_LOG_MEGABYTES} MB. Upload a smaller part of the log.`);
  }
  const response = await fetch("/api/analyses", { method: "POST", body: file }).catch(() => null);
  const result = await response?.json().catch(() => null);
  if (!response?.ok || !result) {
    throw new Error(result?.message ?? "The log could not be sent. Check your connection and try again.");
  }
  return { ...result, file_name: file.name };
}
