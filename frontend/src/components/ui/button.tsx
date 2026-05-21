import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-recall text-sm font-medium transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-recall-accent focus-visible:ring-offset-2 focus-visible:ring-offset-recall-bg disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      variant: {
        default:
          "bg-recall-accent text-white shadow-recall hover:bg-recall-accent-hover hover:shadow-recall-glow",
        secondary:
          "bg-recall-blue text-white shadow-recall hover:bg-blue-600",
        outline:
          "border border-recall-border bg-transparent text-recall-text-on-dark hover:border-recall-accent/40 hover:bg-recall-card",
        ghost: "text-recall-text-muted-dark hover:bg-recall-card hover:text-recall-text-on-dark",
        destructive: "bg-red-600/90 text-white hover:bg-red-600",
        light:
          "border border-recall-muted bg-recall-surface text-recall-text-primary shadow-recall hover:bg-recall-muted/50",
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-8 rounded-recall px-3 text-xs",
        lg: "h-11 rounded-recall-lg px-8 text-base",
      },
    },
    defaultVariants: { variant: "default", size: "default" },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "button";
    return (
      <Comp className={cn(buttonVariants({ variant, size, className }))} ref={ref} {...props} />
    );
  }
);
Button.displayName = "Button";

export { Button, buttonVariants };
