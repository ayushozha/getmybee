# MongoDB Collections

MongoDB is for flexible document workloads, not a replacement for every relational table.

Recommended collections:

| Collection | Owner | Purpose |
| --- | --- | --- |
| `content_drafts` | content-service | Draft payloads, platform-specific composer state, generated variants. |
| `feed_items` | feed-service | Denormalized timeline documents optimized for read latency. |
| `timeline_snapshots` | feed-service | Per-user feed windows and ranking explanation snapshots. |
| `agent_run_documents` | agent-orchestrator | Large plan traces, intermediate reasoning artifacts safe to store, tool IO summaries. |
| `memory_documents` | memory-service | Long-form memory text and retrieval metadata linked to vector IDs. |
| `moderation_evidence` | moderation-service | Model review evidence, media scan summaries, human review context. |

Rules:

- Store document IDs that map back to PostgreSQL owners when there is a source-of-truth entity.
- Keep indexes query-driven. Do not add indexes speculatively.
- Never let MongoDB become the only source of truth for auth, billing, ownership, or moderation enforcement.
