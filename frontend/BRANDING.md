# Recall — Brand & Design System

## Brand identity

**Recall** is a calm, intelligent workplace assistant focused on clarity, organization, and reducing cognitive overload.

**Feels:** modern, professional, minimal, trustworthy, enterprise-ready, human-centered.

**Avoid:** flashy AI aesthetics, cyberpunk/robotic visuals, surveillance vibes, overwhelming productivity UI.

## Product philosophy

- The AI **never** acts autonomously.
- Recall only **suggests** reminders, insights, and follow-ups.
- Users always **approve**, **edit**, or **dismiss**.

## Design inspiration

Linear · Notion · Vercel · Arc Browser · Stripe Dashboard

## Color palette

| Token | Hex | Usage |
|-------|-----|--------|
| Primary background | `#0F172A` | App shell, dashboard |
| Primary accent | `#6366F1` | CTAs, highlights |
| Secondary accent | `#3B82F6` | Secondary actions, icons |
| Surface | `#FFFFFF` | Reminder cards, light panels |
| Muted gray | `#E5E7EB` | Borders on light surfaces |
| Primary text | `#111827` | Body on light cards |
| Secondary text | `#6B7280` | Supporting copy on light cards |
| Text on dark | `#F8FAFC` | Headlines on dashboard |
| Muted on dark | `#94A3B8` | Descriptions on dashboard |
| Card (dark) | `#1E293B` | Dashboard cards |

## Typography

**Inter** — entire app (`next/font/google`)

## UI stack

- Tailwind CSS (`recall-*` tokens in `tailwind.config.ts`)
- shadcn-style components (`src/components/ui/`)
- Lucide icons

## Logo

- File: `public/recall-logo.png` (from `other/Recall_Logo.png`)
- Component: `src/components/brand/logo.tsx`
- Represents: memory, context linking, connected nodes, abstract “R”

## Key UI patterns

- Dark dashboard (`bg-recall-bg`)
- White suggestion cards (`recall-card-light`)
- Soft shadows (`shadow-recall`, `shadow-recall-lg`)
- Rounded corners (`rounded-recall`, `rounded-recall-lg`)
- Subtle hover transitions (`duration-200`)
- Trust banner on home, login, dashboard

## Dashboard sections

1. Daily briefing
2. Integrations (Slack / Google Calendar)
3. Slack summaries (recent commitments)
4. Upcoming meetings
5. Suggested reminders (Approve / Edit / Dismiss)

## Emotional goal

> “Recall helps me stay mentally organized without taking control away from me.”
