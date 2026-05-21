"use client";

import { Calendar } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

type Props = {
  count: number;
  googleCalendarConnected: boolean;
};

export function UpcomingMeetingsPanel({ count, googleCalendarConnected }: Props) {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-2 text-recall-accent">
          <Calendar className="h-4 w-4" />
          <span className="text-xs font-semibold uppercase tracking-wider">Upcoming meetings</span>
        </div>
        <CardTitle className="text-lg">Next 7 days</CardTitle>
        <CardDescription>
          Calendar context helps Recall align reminders with your schedule.
        </CardDescription>
      </CardHeader>
      <CardContent>
        {!googleCalendarConnected ? (
          <p className="text-sm text-recall-text-muted-dark">
            Connect Google Calendar to match reminders with meetings.
          </p>
        ) : (
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-semibold tabular-nums text-recall-text-on-dark">
              {count}
            </span>
            <span className="text-sm text-recall-text-muted-dark">
              meeting{count === 1 ? "" : "s"} synced
            </span>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
