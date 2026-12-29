import { MAX_LOG_MEGABYTES } from "@/lib/overview";

const API_URL = process.env.ANALYSIS_API_URL ?? (process.env.NODE_ENV === "development" ? "http://127.0.0.1:8000" : "");
const TIMEOUT_MS = 50_000;

const MESSAGES: Record<number, string> = {
  413: `This file is larger than ${MAX_LOG_MEGABYTES} MB. Upload a smaller part of the log.`,
  422: "No line in this file could be read. Upload an Nginx or Apache access log, or a Linux auth.log.",
};

function failure(status: number, message: string) {
  return Response.json({ message }, { status });
}

export async function POST(request: Request) {
  if (!API_URL) {
    return failure(503, "Log analysis is not available on this website yet. You can still open the live demo.");
  }
  try {
    const log = await request.arrayBuffer();
    if (log.byteLength > MAX_LOG_MEGABYTES * 1024 * 1024) return failure(413, MESSAGES[413]);
    const response = await fetch(`${API_URL}/v1/analyses`, {
      method: "POST",
      body: log,
      cache: "no-store",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (response.ok) return Response.json(await response.json());
    return failure(response.status, MESSAGES[response.status] ?? "The log could not be analysed. Try again.");
  } catch {
    return failure(502, "The analysis service did not answer. Wait a minute and try again.");
  }
}
