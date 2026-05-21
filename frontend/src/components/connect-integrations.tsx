"use client";

import { Calendar, Loader2, MessageSquare } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { ConnectionStatus } from "@/lib/api";
import { api } from "@/lib/api";

type Props = {
  status: ConnectionStatus | null;
  onSync?: () => void;
  syncing?: boolean;
};

export function ConnectIntegrations({ status, onSync, syncing }: Props) {
  async function connectSlack() {
    const { authorize_url } = await api.slackAuthUrl();
    window.location.href = authorize_url;
  }

  async function connectGoogleCalendar() {
    const { authorize_url } = await api.googleCalendarAuthUrl();
    window.location.href = authorize_url;
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Integrations</CardTitle>
        <CardDescription>
          Read-only connections. Recall ingests context to suggest — never posts or edits on your
          behalf.
        </CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-3">
        <Button
          variant={status?.slack_connected ? "outline" : "default"}
          onClick={connectSlack}
          className="w-full justify-start gap-2"
        >
          <MessageSquare className="h-4 w-4" />
          {status?.slack_connected ? "Slack connected" : "Connect Slack"}
        </Button>
        <Button
          variant={status?.google_calendar_connected ? "outline" : "secondary"}
          onClick={connectGoogleCalendar}
          className="w-full justify-start gap-2"
        >
          <Calendar className="h-4 w-4" />
          {status?.google_calendar_connected
            ? "Google Calendar connected"
            : "Connect Google Calendar"}
        </Button>
        {onSync && (
          <Button variant="ghost" onClick={onSync} disabled={syncing} className="w-full gap-2">
            {syncing && <Loader2 className="h-4 w-4 animate-spin" />}
            Sync & analyze
          </Button>
        )}
      </CardContent>
    </Card>
  );
}
