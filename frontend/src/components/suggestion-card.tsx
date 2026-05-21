"use client";

import { useState } from "react";
import { Check, Pencil, X } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import type { Suggestion } from "@/lib/api";
import { api } from "@/lib/api";

type Props = {
  suggestion: Suggestion;
  onUpdate: (updated: Suggestion) => void;
};

export function SuggestionCard({ suggestion, onUpdate }: Props) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(suggestion.content);
  const [loading, setLoading] = useState(false);

  async function handleApprove() {
    setLoading(true);
    try {
      onUpdate(await api.approveSuggestion(suggestion.id));
    } finally {
      setLoading(false);
    }
  }

  async function handleDismiss() {
    setLoading(true);
    try {
      onUpdate(await api.dismissSuggestion(suggestion.id));
    } finally {
      setLoading(false);
    }
  }

  async function handleSaveEdit() {
    setLoading(true);
    try {
      const updated = await api.updateSuggestion(suggestion.id, { content: draft });
      onUpdate(updated);
      setEditing(false);
    } finally {
      setLoading(false);
    }
  }

  const statusVariant =
    suggestion.status === "approved"
      ? "success"
      : suggestion.status === "dismissed"
        ? "secondary"
        : "warning";

  return (
    <Card className="recall-card-light animate-fade-in hover:shadow-recall-lg">
      <CardHeader className="space-y-3 border-b border-recall-muted/60 pb-4">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="default">Suggested Reminder</Badge>
          <Badge variant={statusVariant} className="capitalize">
            {suggestion.status}
          </Badge>
        </div>
        <CardTitle className="sr-only">Suggested Reminder</CardTitle>
        {suggestion.source_summary && (
          <CardDescription className="text-xs text-recall-text-secondary">
            {suggestion.source_summary}
          </CardDescription>
        )}
      </CardHeader>
      <CardContent className="space-y-5 pt-5">
        {editing ? (
          <Textarea value={draft} onChange={(e) => setDraft(e.target.value)} rows={4} />
        ) : (
          <p className="text-sm leading-relaxed text-recall-text-primary">{suggestion.content}</p>
        )}

        {suggestion.status === "pending" && (
          <div className="flex flex-wrap gap-2">
            {editing ? (
              <>
                <Button size="sm" onClick={handleSaveEdit} disabled={loading}>
                  Save edit
                </Button>
                <Button
                  size="sm"
                  variant="light"
                  onClick={() => setEditing(false)}
                  disabled={loading}
                >
                  Cancel
                </Button>
              </>
            ) : (
              <>
                <Button size="sm" onClick={handleApprove} disabled={loading}>
                  <Check className="h-4 w-4" />
                  Approve
                </Button>
                <Button size="sm" variant="light" onClick={() => setEditing(true)} disabled={loading}>
                  <Pencil className="h-4 w-4" />
                  Edit
                </Button>
                <Button size="sm" variant="ghost" onClick={handleDismiss} disabled={loading}>
                  <X className="h-4 w-4" />
                  Dismiss
                </Button>
              </>
            )}
          </div>
        )}

        <p className="text-xs text-recall-text-secondary">
          Recall only suggests — you approve, edit, or dismiss. Nothing is sent automatically.
        </p>
      </CardContent>
    </Card>
  );
}
