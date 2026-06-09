# Agentic Memory Stores

Use layered memory instead of one generic vector database for everything.

| Memory layer | Default store | Escalate to | Purpose |
| --- | --- | --- | --- |
| Ephemeral run context | Redis or in-process | None | Short-lived scratch state for a single run. |
| Session memory | PostgreSQL | MongoDB document sidecar | Conversation and workflow state that needs auditability. |
| Semantic memory | PostgreSQL pgvector | Qdrant or another dedicated vector DB | Embedding search for users, teams, content, and agents. |
| Relational memory | PostgreSQL | Neo4j | Explicit relationships between users, posts, topics, agents, and decisions. |
| Evaluation memory | PostgreSQL plus object storage | Warehouse | Agent outputs, scores, regressions, and prompt/version lineage. |

Default rule: start with pgvector inside PostgreSQL because this repo already has an InsForge/Postgres base. Move to Qdrant only when vector query volume, multi-index needs, or recall/latency targets justify a separate operational surface.
