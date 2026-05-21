import * as React from "react";
import { cn } from "@/lib/utils";

const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, type, ...props }, ref) => (
    <input
      type={type}
      className={cn(
        "flex h-10 w-full rounded-recall border border-recall-border bg-recall-card px-3 py-2 text-sm text-recall-text-on-dark shadow-recall transition-colors placeholder:text-recall-text-muted-dark focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-recall-accent focus-visible:ring-offset-2 focus-visible:ring-offset-recall-bg disabled:cursor-not-allowed disabled:opacity-50",
        className
      )}
      ref={ref}
      {...props}
    />
  )
);
Input.displayName = "Input";

export { Input };
