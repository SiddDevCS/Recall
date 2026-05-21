# AI Workplace Intelligence Assistant (MVP)

Human-in-the-loop workplace assistant that **only suggests** reminders, tasks, and insights from Slack messages and Google Calendar events. Users always approve, edit, or dismiss — the AI never takes autonomous actions.

## Architecture

```
26APP/
├── frontend/          # Next.js 15 + Tailwind + shadcn-style UI
├── backend/           # FastAPI (async) + OpenAI + OAuth
├── database/          # PostgreSQL schema
└── docker-compose.yml # Local Postgres
```

## Core constraints

- No automatic Slack messages or emails
- No automatic calendar modifications
- Suggestions require explicit user approval

## Prerequisites

- Node.js 18+
- Python 3.11+
- Docker (for PostgreSQL)
- [Slack app](https://api.slack.com/apps) with OAuth redirect: `http://localhost:8000/api/oauth/slack/callback`
- OpenAI API key (optional — mock extraction runs without it)

## Quick start

### 1. Database

```bash
docker compose up -d
```

Schema is applied automatically from `database/schema.sql`.

Postgres listens on **host port 5433** (not 5432) so it does not conflict with a local PostgreSQL install. If you already have `backend/.env`, set `DATABASE_URL` to use port `5433`.

### 2. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env: SECRET_KEY, ENCRYPTION_KEY, SLACK_*, OPENAI_API_KEY
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 3. Frontend

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```

App: http://localhost:3000

## MVP workflow (priority order)

1. **Login** — email sign-in at `/login`
2. **Connect Slack** — Dashboard → Connect Slack → OAuth
3. **Sync & analyze** — Dashboard → “Sync & analyze” or `POST /api/analysis/pipeline`
4. **Review suggestions** — Approve / Edit / Dismiss on each card
5. **Google Calendar** — Connect Google Calendar when OAuth credentials are set (see below)

## API overview

| Endpoint | Description |
|----------|-------------|
| `POST /api/auth/login` | Email login, returns JWT |
| `GET /api/oauth/slack/start` | Slack OAuth URL |
| `GET /api/oauth/slack/callback` | Slack OAuth callback |
| `POST /api/slack/sync` | Ingest recent channel messages |
| `POST /api/slack/webhook` | Slack Events API (optional) |
| `POST /api/analysis/pipeline` | Sync → extract → match calendar → suggest |
| `GET /api/suggestions` | List suggestions |
| `POST /api/suggestions/{id}/approve` | Human approval |
| `PATCH /api/suggestions/{id}` | Edit content |
| `POST /api/suggestions/{id}/dismiss` | Dismiss |
| `GET /api/briefing/daily` | Daily briefing stats |

## Slack app setup

1. Create a Slack app at https://api.slack.com/apps
2. **OAuth & Permissions** → Redirect URL: `http://localhost:8000/api/oauth/slack/callback`
3. Bot Token Scopes: `channels:history`, `channels:read`, `groups:history`, `groups:read`, `im:history`, `users:read`
4. Install to workspace and copy Client ID / Secret to `backend/.env`
5. (Optional) **Event Subscriptions** → Request URL: `https://<your-tunnel>/api/slack/webhook` for real-time ingestion

## Google Calendar setup

No extra Python packages — OAuth uses `httpx` already in `requirements.txt`.

1. Open [Google Cloud Console](https://console.cloud.google.com/) → create or select a project.
2. **APIs & Services** → **Library** → enable **Google Calendar API**.
3. **APIs & Services** → **OAuth consent screen** → configure (External is fine for dev) → add your Gmail as a test user.
4. **Credentials** → **Create credentials** → **OAuth client ID** → type **Web application**.
5. **Authorized redirect URIs** (must match exactly):
   ```
   http://localhost:8000/api/oauth/google/callback
   ```
6. Copy **Client ID** and **Client secret** into `backend/.env`:
   ```env
   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-client-secret
   GOOGLE_REDIRECT_URI=http://localhost:8000/api/oauth/google/callback
   ```
7. Restart the backend (`uvicorn` reloads on `.env` changes if you restart the process).
8. In the Recall dashboard → **Connect Google Calendar** → sign in → allow read-only calendar access.
9. Run **Sync & analyze** — upcoming events sync into Recall for deadline/meeting matching.

Routes: `GET /api/oauth/google/start`, `GET /api/oauth/google/callback`. Scope is read-only (`calendar.readonly`).

## OpenAI extraction

Structured JSON extraction via OpenAI chat completions (`response_format: json_schema`). Example commitment:

```json
{
  "task": "Send onboarding metrics",
  "deadline": "Thursday",
  "priority": "high"
}
```

Without `OPENAI_API_KEY`, a lightweight mock extractor runs for local development.

## Suggestion matching example

**Slack:** “I'll send revised pricing before Friday.”  
**Calendar:** “Friday Sales Review”  
**Suggestion:** “You mentioned sending revised pricing before the Sales Review on Friday.”

## Project status

| Feature | Status |
|---------|--------|
| Slack OAuth | ✅ |
| Slack message ingestion | ✅ |
| OpenAI extraction | ✅ |
| Suggestion dashboard + approval | ✅ |
| Google Calendar OAuth + sync | ✅ |
| Slack Events webhook | ✅ |

## License

MIT (MVP — adjust as needed)
