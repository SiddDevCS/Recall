"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { LogOut, RefreshCw } from "lucide-react";
import { RecallLogo } from "@/components/brand/logo";
import { TrustBanner } from "@/components/brand/trust-banner";
import { ConnectIntegrations } from "@/components/connect-integrations";
import { DailyBriefingPanel } from "@/components/daily-briefing";
import { SlackSummaryPanel } from "@/components/slack-summary";
import { SuggestionCard } from "@/components/suggestion-card";
import { UpcomingMeetingsPanel } from "@/components/upcoming-meetings";
import { Button } from "@/components/ui/button";
import {
  api,
  clearAuthToken,
  setAuthToken,
  type Briefing,
  type ConnectionStatus,
  type Suggestion,
  type User,
} from "@/lib/api";

export default function DashboardPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [user, setUser] = useState<User | null>(null);
  const [status, setStatus] = useState<ConnectionStatus | null>(null);
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [syncError, setSyncError] = useState("");
  const [syncResult, setSyncResult] = useState<string | null>(null);
  const [filter, setFilter] = useState<"pending" | "all">("pending");

  const load = useCallback(async () => {
    try {
      const [me, oauth, brief, list] = await Promise.all([
        api.me(),
        api.oauthStatus(),
        api.dailyBriefing(),
        api.listSuggestions(filter === "pending" ? "pending" : undefined),
      ]);
      setUser(me);
      setStatus(oauth);
      setBriefing(brief);
      setSuggestions(list);
    } catch {
      router.push("/login");
    } finally {
      setLoading(false);
    }
  }, [router, filter]);

  useEffect(() => {
    const tokenFromOAuth = searchParams.get("token");
    if (tokenFromOAuth) {
      setAuthToken(tokenFromOAuth);
      router.replace("/dashboard");
    }
    if (!localStorage.getItem("recall_token") && !localStorage.getItem("wia_token")) {
      router.push("/login");
      return;
    }
    load();
  }, [load, router, searchParams]);

  async function handleSync() {
    setSyncing(true);
    setSyncError("");
    setSyncResult(null);
    try {
      const result = await api.runPipeline();
      setSyncResult(
        `Synced ${result.ingested_messages} Slack message(s), analyzed ${result.analyzed_messages}, created ${result.suggestions_created} suggestion(s).`
      );
      await load();
    } catch (err) {
      setSyncError(err instanceof Error ? err.message : "Sync failed");
    } finally {
      setSyncing(false);
    }
  }

  function handleSuggestionUpdate(updated: Suggestion) {
    setSuggestions((prev) => prev.map((s) => (s.id === updated.id ? updated : s)));
    api.dailyBriefing().then(setBriefing);
  }

  function logout() {
    clearAuthToken();
    localStorage.removeItem("recall_user");
    localStorage.removeItem("wia_user");
    router.push("/login");
  }

  const pending = suggestions.filter((s) => s.status === "pending");

  return (
    <div className="min-h-screen bg-recall-bg">
      <header className="sticky top-0 z-20 border-b border-recall-border/60 bg-recall-bg/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-6 py-4">
          <div className="flex items-center gap-6">
            <RecallLogo href="/dashboard" size="xl" />
            {user && (
              <p className="hidden text-sm text-recall-text-muted-dark sm:block">{user.email}</p>
            )}
          </div>
          <div className="flex items-center gap-2">
            <Button variant="secondary" size="sm" onClick={handleSync} disabled={syncing}>
              <RefreshCw className={`h-4 w-4 ${syncing ? "animate-spin" : ""}`} />
              Run analysis
            </Button>
            <Button variant="ghost" size="sm" onClick={logout} aria-label="Sign out">
              <LogOut className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-8 px-6 py-8 animate-fade-in">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-recall-text-on-dark">
            Dashboard
          </h1>
          <p className="mt-1 text-sm text-recall-text-muted-dark">
            Recall helps you stay mentally organized — you approve every suggestion.
          </p>
        </div>

        <TrustBanner compact />

        {syncError && (
          <div className="rounded-recall border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-200">
            {syncError}
          </div>
        )}
        {syncResult && !syncError && (
          <div className="rounded-recall border border-recall-blue/30 bg-recall-blue/10 px-4 py-3 text-sm text-recall-text-on-dark">
            {syncResult}
          </div>
        )}

        <section className="grid gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <DailyBriefingPanel briefing={briefing} loading={loading} />
          </div>
          <ConnectIntegrations status={status} onSync={handleSync} syncing={syncing} />
        </section>

        <section className="grid gap-6 md:grid-cols-2">
          <SlackSummaryPanel
            briefing={briefing}
            slackConnected={status?.slack_connected ?? false}
          />
          <UpcomingMeetingsPanel
            count={briefing?.upcoming_meetings ?? 0}
            googleCalendarConnected={status?.google_calendar_connected ?? false}
          />
        </section>

        <section className="space-y-5">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <h2 className="text-lg font-semibold text-recall-text-on-dark">
                Suggested reminders
              </h2>
              <p className="mt-1 text-sm text-recall-text-muted-dark">
                Approval workflow — review, refine, or dismiss. Nothing happens until you decide.
              </p>
            </div>
            <div className="flex gap-2 rounded-recall border border-recall-border/60 bg-recall-card p-1">
              <Button
                size="sm"
                variant={filter === "pending" ? "default" : "ghost"}
                onClick={() => setFilter("pending")}
              >
                Pending ({pending.length})
              </Button>
              <Button
                size="sm"
                variant={filter === "all" ? "default" : "ghost"}
                onClick={() => setFilter("all")}
              >
                All
              </Button>
            </div>
          </div>

          {loading ? (
            <p className="text-sm text-recall-text-muted-dark">Loading suggestions…</p>
          ) : suggestions.length === 0 ? (
            <div className="rounded-recall-lg border border-dashed border-recall-border px-8 py-16 text-center">
              <p className="text-recall-text-muted-dark">
                No suggestions yet. Connect Slack, invite Recall to a channel, then run analysis.
              </p>
              <Button className="mt-6" onClick={handleSync} disabled={syncing}>
                Sync & generate suggestions
              </Button>
            </div>
          ) : (
            <div className="grid gap-5 md:grid-cols-2">
              {suggestions.map((s) => (
                <SuggestionCard key={s.id} suggestion={s} onUpdate={handleSuggestionUpdate} />
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
