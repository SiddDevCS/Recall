import Link from "next/link";
import { ArrowRight, Brain, Link2, Sparkles } from "lucide-react";
import { RecallLogo } from "@/components/brand/logo";
import { TrustBanner } from "@/components/brand/trust-banner";
import { Button } from "@/components/ui/button";

export default function HomePage() {
  return (
    <main className="relative min-h-screen overflow-hidden">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(99,102,241,0.12)_0%,_transparent_55%)]" />
      <div className="pointer-events-none absolute -right-32 top-1/3 h-96 w-96 rounded-full bg-recall-blue/5 blur-3xl" />

      <header className="relative mx-auto flex max-w-6xl items-center justify-between px-6 py-8">
        <RecallLogo size="md" />
        <Button asChild variant="ghost" size="sm">
          <Link href="/login">Sign in</Link>
        </Button>
      </header>

      <section className="relative mx-auto max-w-6xl px-6 pb-24 pt-8 lg:pt-16">
        <div className="max-w-3xl animate-slide-up">
          <p className="mb-4 inline-flex items-center gap-2 rounded-full border border-recall-border/80 bg-recall-card/60 px-3 py-1 text-xs font-medium text-recall-text-muted-dark">
            <Sparkles className="h-3.5 w-3.5 text-recall-accent" />
            Calm intelligence for your workday
          </p>
          <h1 className="text-4xl font-semibold tracking-tight text-recall-text-on-dark sm:text-5xl lg:text-6xl">
            Stay mentally organized.
            <span className="mt-2 block recall-gradient-text">Without giving up control.</span>
          </h1>
          <p className="mt-6 max-w-xl text-lg leading-relaxed text-recall-text-muted-dark">
            Recall connects Slack and Google Calendar context to suggest reminders and follow-ups. You
            approve, edit, or dismiss every suggestion — nothing is sent or scheduled automatically.
          </p>
        </div>

        <div className="mt-10 flex flex-wrap gap-3 animate-fade-in">
          <Button asChild size="lg">
            <Link href="/login">
              Get started
              <ArrowRight className="h-4 w-4" />
            </Link>
          </Button>
          <Button asChild variant="outline" size="lg">
            <Link href="/dashboard">Open dashboard</Link>
          </Button>
        </div>

        <div className="mt-12 max-w-2xl">
          <TrustBanner />
        </div>

        <div className="mt-20 grid gap-6 sm:grid-cols-3">
          {[
            {
              icon: Link2,
              title: "Context linking",
              body: "Connect conversations to meetings so reminders land when they matter.",
            },
            {
              icon: Brain,
              title: "Less cognitive load",
              body: "Surface commitments and deadlines without digging through threads.",
            },
            {
              icon: Sparkles,
              title: "Human approval",
              body: "Every action waits for you. Recall suggests — you decide.",
            },
          ].map(({ icon: Icon, title, body }) => (
            <div key={title} className="recall-card-surface p-6">
              <Icon className="mb-4 h-5 w-5 text-recall-accent" />
              <h3 className="font-medium text-recall-text-on-dark">{title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-recall-text-muted-dark">{body}</p>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
