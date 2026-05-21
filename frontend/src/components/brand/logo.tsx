import Image from "next/image";
import Link from "next/link";
import { cn } from "@/lib/utils";

type Props = {
  href?: string | false;
  size?: "sm" | "md" | "lg" | "xl";
  showWordmark?: boolean;
  className?: string;
};

/** Tailwind height + approximate intrinsic width for Next/Image */
const sizes = {
  sm: { className: "h-8 w-auto", width: 120, height: 32 },
  md: { className: "h-10 w-auto", width: 150, height: 40 },
  lg: { className: "h-12 w-auto", width: 180, height: 48 },
  xl: { className: "h-14 w-auto sm:h-16", width: 220, height: 64 },
} as const;

export function RecallLogo({ href = "/", size = "md", showWordmark = true, className }: Props) {
  const linkable = href !== false;
  const dim = sizes[size];

  const content = (
    <div className={cn("flex items-center", className)}>
      <Image
        src="/recall-logo.png"
        alt="Recall"
        width={dim.width}
        height={dim.height}
        className={cn("object-contain", dim.className)}
        priority
      />
      {!showWordmark && <span className="sr-only">Recall</span>}
    </div>
  );

  if (!linkable) return content;

  return (
    <Link href={href as string} className="inline-flex transition-opacity hover:opacity-90">
      {content}
    </Link>
  );
}
