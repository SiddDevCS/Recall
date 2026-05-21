import * as React from "react";
import { cn } from "@/lib/utils";

const Textarea = React.forwardRef<HTMLTextAreaElement, React.TextareaHTMLAttributes<HTMLTextAreaElement>>(
  ({ className, ...props }, ref) => (
    <textarea
      className={cn(
        "flex min-h-[88px] w-full rounded-recall border border-recall-border bg-recall-bg/50 px-3 py-2 text-sm text-recall-text-primary shadow-recall transition-colors placeholder:text-recall-text-secondary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-recall-accent disabled:cursor-not-allowed disabled:opacity-50",
        className
      )}
      ref={ref}
      {...props}
    />
  )
);
Textarea.displayName = "Textarea";

export { Textarea };
