"use client";

import { Calendar, CheckCircle2, Inbox, Sparkles } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { Briefing } from "@/lib/api";

type Props = {
  briefing: Briefing | null;
  loading?: boolean;
};

export function DailyBriefingPanel({ briefing, loading }: Props) {
  return (
    <Card className="h-full overflow-hidden border-recall-accent/20 shadow-recall-lg">
      <div className="h-1 bg-gradient-to-r from-recall-accent via-recall-blue to-recall-accent/40" />
      <CardHeader>
        <div className="flex items-center gap-2 text-recall-accent">
          <Sparkles className="h-4 w-4" />
          <span className="text-xs font-semibold uppercase tracking-wider">Daily briefing</span>
        </div>
        <CardTitle className="text-xl">Your day at a glance</CardTitle>
        <CardDescription>
          {loading
            ? "Loading briefing…"
            : briefing?.headline || "Connect Slack to start building your briefing."}
        </CardDescription>
      </CardHeader>
      <CardContent className="grid gap-4 sm:grid-cols-3">
        <Stat icon={Inbox} label="Pending suggestions" value={briefing?.pending_count ?? 0} />
        <Stat icon={CheckCircle2} label="Approved today" value={briefing?.approved_today ?? 0} />
        <Stat icon={Calendar} label="Upcoming meetings" value={briefing?.upcoming_meetings ?? 0} />
      </CardContent>
    </Card>
  );
}

function Stat({
  icon: Icon,
  label,
  value,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  value: number;
}) {
  return (
    <div className="rounded-recall border border-recall-border/50 bg-recall-bg/40 p-4 transition-colors hover:border-recall-accent/30">
      <Icon className="mb-2 h-4 w-4 text-recall-blue" />
      <p className="text-2xl font-semibold tabular-nums text-recall-text-on-dark">{value}</p>
      <p className="text-xs text-recall-text-muted-dark">{label}</p>
    </div>
  );
}
