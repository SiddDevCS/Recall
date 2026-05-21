"use client";

import { MessageSquare } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { Briefing } from "@/lib/api";

type Props = {
  briefing: Briefing | null;
  slackConnected: boolean;
};

export function SlackSummaryPanel({ briefing, slackConnected }: Props) {
  const items = briefing?.recent_commitments ?? [];

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-2 text-recall-blue">
          <MessageSquare className="h-4 w-4" />
          <span className="text-xs font-semibold uppercase tracking-wider">Slack summaries</span>
        </div>
        <CardTitle className="text-lg">Recent commitments</CardTitle>
        <CardDescription>
          Detected from your connected Slack workspace — suggestions only, no auto-actions.
        </CardDescription>
      </CardHeader>
      <CardContent>
        {!slackConnected ? (
          <p className="text-sm text-recall-text-muted-dark">Connect Slack to see commitment summaries.</p>
        ) : items.length === 0 ? (
          <p className="text-sm text-recall-text-muted-dark">
            Run sync & analyze after inviting Recall to a channel with messages.
          </p>
        ) : (
          <ul className="space-y-3">
            {items.map((item) => (
              <li
                key={item}
                className="rounded-recall border border-recall-border/40 bg-recall-bg/30 px-3 py-2 text-sm text-recall-text-on-dark"
              >
                {item}
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
