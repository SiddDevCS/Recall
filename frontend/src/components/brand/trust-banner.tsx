import { Shield } from "lucide-react";
import { cn } from "@/lib/utils";

type Props = {
  className?: string;
  compact?: boolean;
};

export function TrustBanner({ className, compact }: Props) {
  return (
    <div
      className={cn(
        "flex items-start gap-3 rounded-recall border border-recall-accent/20 bg-recall-accent/5 px-4 py-3",
        compact ? "text-xs" : "text-sm",
        className
      )}
    >
      <Shield className="mt-0.5 h-4 w-4 shrink-0 text-recall-accent" aria-hidden />
      <p className="leading-relaxed text-recall-text-muted-dark">
        <span className="font-medium text-recall-text-on-dark">You stay in control.</span> Recall
        only suggests reminders and follow-ups — it never sends messages, emails, or calendar
        updates without your approval.
      </p>
    </div>
  );
}
