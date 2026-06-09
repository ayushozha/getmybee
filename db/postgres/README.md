# PostgreSQL Store

PostgreSQL is the default transactional source of truth.

Use it for:

- Accounts, profiles, tenancy, and auth-adjacent data.
- Posts and publishing state.
- Follows, blocks, and relationship edges that need strong constraints.
- Agent runs, tool calls, audit logs, and moderation decisions.
- Append-only event/outbox records.
- pgvector-backed embeddings until retrieval scale requires a dedicated vector database.

Rules:

- Each service owns its schema and is the only writer for that schema.
- Cross-service reads should go through APIs or event-driven read models.
- Use an outbox table for domain events that must be published reliably.
- Use RLS where user-scoped direct SDK access is allowed through InsForge.
- Partition high-volume append-only tables by time or tenant before they become painful.
