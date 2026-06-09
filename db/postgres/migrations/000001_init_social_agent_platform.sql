CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS identity;
CREATE SCHEMA IF NOT EXISTS content;
CREATE SCHEMA IF NOT EXISTS social_graph;
CREATE SCHEMA IF NOT EXISTS agents;
CREATE SCHEMA IF NOT EXISTS moderation;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS messaging;

CREATE TABLE IF NOT EXISTS identity.accounts (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  handle text NOT NULL,
  display_name text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, handle)
);

CREATE TABLE IF NOT EXISTS content.posts (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  author_id uuid NOT NULL,
  status text NOT NULL CHECK (status IN ('draft', 'queued', 'published', 'archived', 'removed')),
  visibility text NOT NULL CHECK (visibility IN ('public', 'followers', 'private', 'team')),
  body text,
  published_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS posts_tenant_author_idx ON content.posts (tenant_id, author_id, created_at DESC);
CREATE INDEX IF NOT EXISTS posts_published_idx ON content.posts (tenant_id, published_at DESC) WHERE status = 'published';

CREATE TABLE IF NOT EXISTS content.media_assets (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  storage_key text NOT NULL,
  public_url text NOT NULL,
  media_type text NOT NULL,
  byte_size bigint NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS social_graph.follows (
  tenant_id uuid NOT NULL,
  follower_id uuid NOT NULL,
  followed_id uuid NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, follower_id, followed_id)
);

CREATE INDEX IF NOT EXISTS follows_followed_idx ON social_graph.follows (tenant_id, followed_id, follower_id);

CREATE TABLE IF NOT EXISTS agents.runs (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  requested_by uuid NOT NULL,
  target_account_id uuid NOT NULL,
  task_kind text NOT NULL,
  status text NOT NULL,
  input_ref jsonb NOT NULL,
  policy_profile text NOT NULL,
  result_ref jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS agent_runs_tenant_status_idx ON agents.runs (tenant_id, status, created_at DESC);

CREATE TABLE IF NOT EXISTS agents.tool_calls (
  id uuid PRIMARY KEY,
  run_id uuid NOT NULL REFERENCES agents.runs (id) ON DELETE CASCADE,
  tool_name text NOT NULL,
  request jsonb NOT NULL,
  response jsonb,
  status text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS agents.memories (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  owner_id uuid NOT NULL,
  scope text NOT NULL CHECK (scope IN ('user', 'team', 'agent', 'tenant')),
  content text NOT NULL,
  embedding vector(1536),
  retention_class text NOT NULL CHECK (retention_class IN ('ephemeral', 'session', 'long_term', 'legal_hold')),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS memories_tenant_owner_idx ON agents.memories (tenant_id, owner_id, created_at DESC);

CREATE TABLE IF NOT EXISTS moderation.decisions (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  subject_type text NOT NULL,
  subject_id uuid NOT NULL,
  outcome text NOT NULL CHECK (outcome IN ('allow', 'limit', 'remove', 'escalate')),
  decided_by text NOT NULL CHECK (decided_by IN ('policy', 'model', 'human')),
  reason jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS messaging.conversations (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  created_by uuid NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS messaging.messages (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  conversation_id uuid NOT NULL REFERENCES messaging.conversations (id) ON DELETE CASCADE,
  sender_id uuid NOT NULL,
  body text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS analytics.events (
  id uuid PRIMARY KEY,
  tenant_id uuid NOT NULL,
  actor_id uuid,
  event_type text NOT NULL,
  properties jsonb NOT NULL DEFAULT '{}'::jsonb,
  occurred_at timestamptz NOT NULL,
  received_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS analytics_events_type_time_idx ON analytics.events (tenant_id, event_type, occurred_at DESC);

CREATE TABLE IF NOT EXISTS analytics.outbox_events (
  id uuid PRIMARY KEY,
  aggregate_type text NOT NULL,
  aggregate_id uuid NOT NULL,
  event_type text NOT NULL,
  payload jsonb NOT NULL,
  occurred_at timestamptz NOT NULL DEFAULT now(),
  published_at timestamptz
);

CREATE INDEX IF NOT EXISTS outbox_unpublished_idx ON analytics.outbox_events (occurred_at) WHERE published_at IS NULL;
