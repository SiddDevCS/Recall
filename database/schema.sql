-- AI Workplace Intelligence Assistant — PostgreSQL schema

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TYPE suggestion_status AS ENUM ('pending', 'approved', 'dismissed');
CREATE TYPE suggestion_type AS ENUM ('reminder', 'task', 'insight', 'follow_up');

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    name VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE oauth_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider VARCHAR(50) NOT NULL, -- 'slack' | 'microsoft'
    access_token_encrypted TEXT NOT NULL,
    refresh_token_encrypted TEXT,
    token_expires_at TIMESTAMPTZ,
    provider_user_id VARCHAR(255),
    scopes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, provider)
);

CREATE TABLE slack_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    slack_message_id VARCHAR(64) NOT NULL,
    channel_id VARCHAR(64) NOT NULL,
    channel_name VARCHAR(255),
    message_text TEXT NOT NULL,
    sender_id VARCHAR(64),
    sender_name VARCHAR(255),
    message_timestamp TIMESTAMPTZ NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    analyzed_at TIMESTAMPTZ,
    UNIQUE (user_id, slack_message_id)
);

CREATE TABLE calendar_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    external_event_id VARCHAR(255) NOT NULL,
    title VARCHAR(512) NOT NULL,
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ NOT NULL,
    location VARCHAR(512),
    synced_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, external_event_id)
);

CREATE TABLE extracted_commitments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    slack_message_id UUID REFERENCES slack_messages(id) ON DELETE SET NULL,
    task TEXT NOT NULL,
    deadline VARCHAR(255),
    priority VARCHAR(50),
    raw_extraction JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE suggestions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type suggestion_type NOT NULL DEFAULT 'reminder',
    content TEXT NOT NULL,
    source_summary TEXT,
    status suggestion_status NOT NULL DEFAULT 'pending',
    related_commitment_id UUID REFERENCES extracted_commitments(id) ON DELETE SET NULL,
    related_event_id UUID REFERENCES calendar_events(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_slack_messages_user_ts ON slack_messages(user_id, message_timestamp DESC);
CREATE INDEX idx_calendar_events_user_start ON calendar_events(user_id, start_time);
CREATE INDEX idx_suggestions_user_status ON suggestions(user_id, status);
