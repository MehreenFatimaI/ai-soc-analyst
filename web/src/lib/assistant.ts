import { type Alert, type Incident, incidentSource, type Overview, type Severity } from "./overview";
import { getSupabase } from "./supabase";

export type Verdict = "true_positive" | "false_positive" | "needs_review";

export interface AiModel {
  name: string;
  label: string;
  model: string;
}

export interface Finding {
  alert_id: string;
  verdict: Verdict;
  severity: Severity;
  reason: string;
  steps: string[];
}

export interface Review {
  summary: string;
  findings: Finding[];
}

export interface ShortAnswer {
  answer: string;
  steps: string[];
}

export interface Turn {
  question: string;
  answer: string;
}

/** An alert with an id that is unique in its log, so that model answers can be matched to it. */
export interface NumberedAlert {
  id: string;
  alert: Alert;
  source: string;
}

export const VERDICTS: Record<Verdict, string> = {
  true_positive: "Real attack",
  false_positive: "False alarm",
  needs_review: "Needs a check",
};

const MODEL_LABELS: Record<string, string> = {
  gemini: "Google Gemini",
  groq: "Groq",
  nvidia: "NVIDIA",
  mistral: "Mistral",
  openrouter: "OpenRouter",
  openai: "OpenAI",
  claude: "Claude",
};

/** The name of a saved review's model, which may no longer be set up in the API. */
export function modelLabel(name: string): string {
  return MODEL_LABELS[name] ?? name;
}

export const MAX_REVIEWED_ALERTS = 20;
const MAX_TURNS = 4;
const SEVERITY_ORDER: Severity[] = ["critical", "high", "medium", "low"];

/** All alerts of a log, most severe first. */
export function numberAlerts({ incidents }: Overview): NumberedAlert[] {
  const alerts = incidents.flatMap((incident: Incident) =>
    incident.alerts.map((alert) => ({ alert, source: incidentSource(incident) })),
  );
  return alerts
    .sort((a, b) => SEVERITY_ORDER.indexOf(a.alert.severity) - SEVERITY_ORDER.indexOf(b.alert.severity))
    .map((item, index) => ({ ...item, id: `A${index + 1}` }));
}

async function request<T>(path: string, body?: object): Promise<T> {
  const { data } = await getSupabase().auth.getSession();
  const response = await fetch(`/api/ai/${path}`, {
    method: body ? "POST" : "GET",
    headers: { Authorization: `Bearer ${data.session?.access_token ?? ""}`, "Content-Type": "application/json" },
    body: body && JSON.stringify(body),
  }).catch(() => null);
  const result = await response?.json().catch(() => null);
  if (!response?.ok || !result) {
    throw new Error(result?.message ?? "The AI model could not be reached. Check your connection and try again.");
  }
  return result;
}

export function listModels(): Promise<AiModel[]> {
  return request("models");
}

export function reviewAlerts(model: string, alerts: NumberedAlert[]): Promise<Review> {
  return request("reviews", {
    model,
    alerts: alerts.slice(0, MAX_REVIEWED_ALERTS).map(({ id, alert }) => ({ ...alert, id })),
  });
}

export function askModel(model: string, alert: Alert, question: string, history: Turn[]): Promise<ShortAnswer> {
  return request("answers", { model, alert: { ...alert, id: "A1" }, question, history: history.slice(-MAX_TURNS) });
}

export async function loadReviews(analysisId: string): Promise<Record<string, Review>> {
  const { data, error } = await getSupabase().from("ai_reviews").select("model, review").eq("analysis_id", analysisId);
  if (error) throw new Error("Saved AI reviews could not be loaded.");
  return Object.fromEntries(data.map(({ model, review }) => [model, review as Review]));
}

export async function saveReview(analysisId: string, model: string, review: Review) {
  const { error } = await getSupabase().from("ai_reviews").insert({ analysis_id: analysisId, model, review });
  if (error) throw new Error("The AI review could not be saved.");
}
