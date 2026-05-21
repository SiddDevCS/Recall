import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        recall: {
          bg: "#0F172A",
          surface: "#FFFFFF",
          card: "#1E293B",
          "card-hover": "#243044",
          border: "#334155",
          accent: "#6366F1",
          "accent-hover": "#5558E3",
          blue: "#3B82F6",
          muted: "#E5E7EB",
          "text-primary": "#111827",
          "text-secondary": "#6B7280",
          "text-on-dark": "#F8FAFC",
          "text-muted-dark": "#94A3B8",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "Inter", "system-ui", "sans-serif"],
      },
      boxShadow: {
        recall: "0 1px 3px 0 rgb(0 0 0 / 0.12), 0 1px 2px -1px rgb(0 0 0 / 0.12)",
        "recall-lg": "0 10px 40px -10px rgb(0 0 0 / 0.35)",
        "recall-glow": "0 0 0 1px rgb(99 102 241 / 0.15), 0 8px 24px -8px rgb(99 102 241 / 0.25)",
      },
      borderRadius: {
        recall: "0.75rem",
        "recall-lg": "1rem",
      },
      animation: {
        "fade-in": "fadeIn 0.4s ease-out",
        "slide-up": "slideUp 0.45s ease-out",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
