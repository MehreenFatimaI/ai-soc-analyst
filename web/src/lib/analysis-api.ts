const LOCAL_API_URL = process.env.NODE_ENV === "development" ? "http://127.0.0.1:8000" : "";
export const API_URL = (process.env.ANALYSIS_API_URL ?? LOCAL_API_URL).replace(/\/$/, "");
const API_KEY = process.env.ANALYSIS_API_KEY;
const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
const SUPABASE_KEY = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
export const TIMEOUT_MS = 50_000;
const MAX_BODY_CHARS = 200_000;

const MESSAGES: Record<number, string> = {
  404: "This AI model is not set up.",
  429: "This AI model has reached its limit. Wait a minute or choose another model.",
};

/** The key that proves to the Python API that a request comes from this website. */
export function apiHeaders(): Record<string, string> {
  return API_KEY ? { Authorization: `Bearer ${API_KEY}` } : {};
}

export function failure(status: number, message: string) {
  return Response.json({ message }, { status });
}

async function isLoggedIn(request: Request): Promise<boolean> {
  const authorization = request.headers.get("authorization");
  if (!authorization || !SUPABASE_URL || !SUPABASE_KEY) return false;
  const response = await fetch(`${SUPABASE_URL}/auth/v1/user`, {
    headers: { apikey: SUPABASE_KEY, authorization },
    cache: "no-store",
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  return response.ok;
}

/** Passes an AI request on to the Python API. Only logged-in users may use the AI provider quota. */
export async function forwardToAi(request: Request, path: string): Promise<Response> {
  try {
    if (!(await isLoggedIn(request))) return failure(401, "Log in to use the AI models.");
    if (!API_URL) return failure(503, "The AI models are not available on this website yet.");
    const body = request.method === "POST" ? await request.text() : undefined;
    if (body && body.length > MAX_BODY_CHARS) return failure(413, "This request is too large.");
    const response = await fetch(`${API_URL}${path}`, {
      method: request.method,
      body,
      headers: { ...apiHeaders(), "Content-Type": "application/json" },
      cache: "no-store",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (response.ok) return Response.json(await response.json());
    return failure(response.status, MESSAGES[response.status] ?? "This AI model gave no usable answer. Try again.");
  } catch {
    return failure(502, "The AI model did not answer. Try again or choose another model.");
  }
}
