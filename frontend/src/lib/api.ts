const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const TOKEN_KEY = "recall_token";
const LEGACY_TOKEN_KEY = "wia_token";

export type User = {
  id: string;
  email: string;
  name: string | null;
  created_at: string;
};

export type Suggestion = {
  id: string;
  type: "reminder" | "task" | "insight" | "follow_up";
  content: string;
  source_summary: string | null;
  status: "pending" | "approved" | "dismissed";
  created_at: string;
  updated_at: string;
};

export type ConnectionStatus = {
  slack_connected: boolean;
  google_calendar_connected: boolean;
  slack_last_sync: string | null;
  google_calendar_last_sync: string | null;
};

export type Briefing = {
  pending_count: number;
  approved_today: number;
  upcoming_meetings: number;
  recent_commitments: string[];
  headline: string;
};

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY) || localStorage.getItem(LEGACY_TOKEN_KEY);
}

export function setAuthToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.removeItem(LEGACY_TOKEN_KEY);
}

export function clearAuthToken(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(LEGACY_TOKEN_KEY);
}

async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    (headers as Record<string, string>)["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    const detail = err.detail;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail) || "Request failed");
  }
  return res.json();
}

export const api = {
  login: (email: string, name?: string) =>
    apiFetch<{ access_token: string; user: User }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, name }),
    }),

  me: () => apiFetch<User>("/api/auth/me"),

  oauthStatus: () => apiFetch<ConnectionStatus>("/api/oauth/status"),

  slackAuthUrl: () => apiFetch<{ authorize_url: string }>("/api/oauth/slack/start"),

  googleCalendarAuthUrl: () =>
    apiFetch<{ authorize_url: string }>("/api/oauth/google/start"),

  syncSlack: () =>
    apiFetch<{ ingested: number; analyzed: number }>("/api/slack/sync", { method: "POST" }),

  runPipeline: () =>
    apiFetch<{
      ingested_messages: number;
      analyzed_messages: number;
      calendar_events_synced: number;
      suggestions_created: number;
    }>("/api/analysis/pipeline", { method: "POST" }),

  listSuggestions: (status?: string) =>
    apiFetch<Suggestion[]>(`/api/suggestions${status ? `?status=${status}` : ""}`),

  generateSuggestions: () =>
    apiFetch<Suggestion[]>("/api/suggestions/generate", { method: "POST" }),

  updateSuggestion: (id: string, data: { content?: string; status?: string }) =>
    apiFetch<Suggestion>(`/api/suggestions/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),

  approveSuggestion: (id: string) =>
    apiFetch<Suggestion>(`/api/suggestions/${id}/approve`, { method: "POST" }),

  dismissSuggestion: (id: string) =>
    apiFetch<Suggestion>(`/api/suggestions/${id}/dismiss`, { method: "POST" }),

  dailyBriefing: () => apiFetch<Briefing>("/api/briefing/daily"),
};
