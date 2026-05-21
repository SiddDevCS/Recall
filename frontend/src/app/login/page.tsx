"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { RecallLogo } from "@/components/brand/logo";
import { TrustBanner } from "@/components/brand/trust-banner";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api, setAuthToken } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const { access_token, user } = await api.login(email, name || undefined);
      setAuthToken(access_token);
      localStorage.setItem("recall_user", JSON.stringify(user));
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative flex min-h-screen flex-col">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(99,102,241,0.1)_0%,_transparent_50%)]" />

      <header className="relative px-6 py-8">
        <RecallLogo size="md" />
      </header>

      <div className="relative mx-auto flex w-full max-w-md flex-1 flex-col justify-center px-6 pb-16">
        <Card className="animate-slide-up border-recall-border/80 shadow-recall-lg">
          <CardHeader className="space-y-3">
            <CardTitle className="text-2xl">Welcome to Recall</CardTitle>
            <CardDescription>
              Sign in to connect Slack and Google Calendar, then review suggestion-only reminders at your
              pace.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <form onSubmit={onSubmit} className="space-y-4">
              <div>
                <label className="mb-1.5 block text-sm font-medium text-recall-text-on-dark">
                  Work email
                </label>
                <Input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com"
                />
              </div>
              <div>
                <label className="mb-1.5 block text-sm font-medium text-recall-text-on-dark">
                  Name <span className="text-recall-text-muted-dark">(optional)</span>
                </label>
                <Input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Alex"
                />
              </div>
              {error && (
                <p className="rounded-recall border border-red-500/30 bg-red-500/10 px-3 py-2 text-sm text-red-200">
                  {error}
                </p>
              )}
              <Button type="submit" className="w-full" size="lg" disabled={loading}>
                {loading ? "Signing in…" : "Continue"}
              </Button>
            </form>
            <TrustBanner compact />
            <p className="text-center text-sm text-recall-text-muted-dark">
              <Link href="/" className="text-recall-accent hover:underline">
                Back to home
              </Link>
            </p>
          </CardContent>
        </Card>
      </div>
    </main>
  );
}
