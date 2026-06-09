# Social Agent Platform Architecture Pattern

This document defines the scaffold pattern for GetMyBee: a social media platform where human users, teams, and AI agents can create, curate, moderate, and learn from social content.

## Goal

Create a monorepo that can start small while preserving the boundaries needed for microservices, multiple databases, agentic memory, and cloud deployment.

Success criteria:

- Every domain has one clear owner.
- PostgreSQL remains the transactional source of truth.
- MongoDB is used for flexible documents and read models, not core ownership.
- Agent memory has separate layers for ephemeral state, semantic retrieval, graph context, and evaluation.
- The load balancer belongs in deployed infrastructure, with only its configuration stored in this repo.
- Local development can run realistic infrastructure without requiring production services.

## Core Pattern

Use a service-owned-data architecture:

1. Each service owns one bounded context.
2. Each service is the only writer to its owned tables or collections.
3. Other services communicate through APIs or events.
4. Shared packages contain contracts, config, and low-risk utilities only.
5. Read models may be duplicated, but write ownership is never duplicated.

## Repository Shape

```text
apps/                  User and admin frontends.
services/              Independently deployable domain services.
packages/              Shared contracts, config, database maps, observability helpers.
contracts/             OpenAPI and AsyncAPI public contracts.
db/                    Database schemas, migrations, and datastore notes.
infra/                 Local compose, Kubernetes, Terraform, observability config.
docs/architecture/     Architecture decisions and implementation patterns.
scripts/               Repo validation and operator scripts.
```

## Service Boundaries

| Service | Owns | Primary store | Secondary stores |
| --- | --- | --- | --- |
| `api-gateway` | External API boundary, auth context, rate limits | None | None |
| `identity-service` | Accounts, profiles, sessions, tenants | PostgreSQL/InsForge Auth | None |
| `content-service` | Posts, media metadata, drafts, publishing | PostgreSQL | MongoDB, object storage |
| `graph-service` | Follows, blocks, relationship edges | PostgreSQL | Neo4j when graph traversal needs justify it |
| `feed-service` | Timelines, ranking snapshots, feed read models | MongoDB | Redis |
| `agent-orchestrator` | Agent runs, plans, tool calls, human handoff | PostgreSQL | MongoDB |
| `memory-service` | Embeddings, memory documents, retrieval policy | PostgreSQL pgvector | Qdrant, Neo4j, MongoDB |
| `messaging-service` | DMs, conversations, presence | PostgreSQL | Redis, InsForge Realtime |
| `moderation-service` | Policy checks, decisions, evidence, appeals | PostgreSQL | MongoDB |
| `notification-service` | Email, push, in-app dispatch | PostgreSQL | Redis |
| `analytics-service` | Product events, agent metrics, rollups | PostgreSQL | Warehouse/object storage |

## Data Store Pattern

### PostgreSQL

Use PostgreSQL for records that need constraints, joins, transactions, auditability, RLS, or strong ownership. In this scaffold, PostgreSQL schemas map to service domains:

- `identity`
- `content`
- `social_graph`
- `agents`
- `moderation`
- `messaging`
- `analytics`

The local compose file uses `pgvector/pgvector:pg17` so semantic memory can start inside PostgreSQL.

### MongoDB

Use MongoDB for flexible documents:

- Content drafts with per-platform payloads.
- Feed documents optimized for reads.
- Agent run traces and large tool IO summaries.
- Moderation evidence bundles.
- Memory document sidecars.

MongoDB should not own auth, billing, hard moderation enforcement, or tenancy.

### Redis

Use Redis for short-lived state:

- Rate limit counters.
- Session-adjacent cache.
- Feed cache.
- Realtime presence.
- Idempotency keys.

### NATS

Use NATS JetStream locally as the event bus scaffold. Production can keep NATS, use a managed event bus, or use Kafka if ordering, replay, and stream volume require it.

### Agentic Databases

Use layered agent memory:

| Layer | Store | Notes |
| --- | --- | --- |
| Ephemeral run memory | In-process or Redis | Deleted after a run or short TTL. |
| Session memory | PostgreSQL | Auditable workflow state. |
| Semantic memory | PostgreSQL pgvector first | Move to Qdrant when query volume or multi-index requirements justify it. |
| Document memory | MongoDB | Raw memory text and metadata. |
| Graph memory | PostgreSQL first, Neo4j later | Use Neo4j for deep traversal, recommendations, or explainability. |
| Evaluation memory | PostgreSQL plus object storage | Prompt versions, scores, regressions, model outputs. |

## Load Balancer Placement

The load balancer is not an application package in the monorepo. It belongs in the runtime infrastructure.

Store its desired configuration in `infra/`, then deploy it in one of these places:

| Deployment model | Load balancer lives here | Repo files |
| --- | --- | --- |
| InsForge/Vercel/Fly-style early deployment | Platform edge, managed by provider | Deployment config and service env notes |
| Kubernetes | Cloud L4/L7 load balancer plus Gateway API or Ingress controller | `infra/kubernetes/gateway/*` |
| Cloud VM/container platform | Cloud load balancer in front of API gateway containers | `infra/terraform/*` |
| Local development | Usually none; Docker port mapping is enough | `infra/compose/docker-compose.local.yml` |

Recommended production shape:

```text
Internet
  -> DNS
  -> CDN/WAF
  -> Cloud L7 load balancer
  -> Kubernetes Gateway or Ingress controller
  -> api-gateway service
  -> internal ClusterIP services
  -> private databases and event bus
```

Do not expose databases directly to the public internet. Put Postgres, MongoDB, Redis, Qdrant, and Neo4j on private networking with service credentials and backups.

## Request Flow

```mermaid
flowchart LR
  User["User or Agent Client"] --> Edge["CDN/WAF/Load Balancer"]
  Edge --> Gateway["api-gateway"]
  Gateway --> Identity["identity-service"]
  Gateway --> Content["content-service"]
  Gateway --> Feed["feed-service"]
  Content --> Moderation["moderation-service"]
  Content --> Bus["NATS/Event Bus"]
  Bus --> Feed
  Bus --> Orchestrator["agent-orchestrator"]
  Orchestrator --> Memory["memory-service"]
  Memory --> Vector["pgvector/Qdrant"]
  Memory --> Graph["Neo4j optional"]
  Feed --> Mongo["MongoDB Read Models"]
  Identity --> Postgres["PostgreSQL/InsForge"]
  Content --> Postgres
  Moderation --> Postgres
```

## Eventing Pattern

Use event envelopes from `packages/contracts`:

- `id`
- `type`
- `version`
- `occurredAt`
- `producer`
- `tenantId`
- `actorId`
- `correlationId`
- `causationId`
- `payload`

High-value events:

- `identity.account.created`
- `content.post.created`
- `content.post.published`
- `graph.follow.created`
- `agent.run.requested`
- `agent.run.completed`
- `memory.item.written`
- `moderation.decision.created`
- `notification.requested`
- `analytics.event.recorded`

Use the outbox pattern for events created inside a database transaction.

## API Pattern

Public clients should call `api-gateway` first. Exceptions:

- User-scoped InsForge SDK calls are allowed only when RLS policies and SDK docs explicitly support the use case.
- Static assets and media can be served by object storage/CDN.
- Webhooks should terminate at gateway or dedicated webhook service, then publish internal events.

## Security Pattern

- Keep `.env`, `.env.*`, and `.insforge/` uncommitted.
- Treat `INSFORGE_API_KEY` as server-only.
- Use RLS for user-scoped direct database access.
- Use service-to-service auth for internal APIs.
- Store model provider keys server-side only.
- Log policy decisions and agent tool calls.
- Require human approval for high-risk agent actions until trust is earned.
- Keep moderation enforcement in backend services, not frontend UI state.

## Evolution Plan

### Phase 1: Scaffold and MVP

- Use InsForge for auth, Postgres, storage, realtime, and AI gateway where it fits.
- Build a small web app and API gateway.
- Keep services as package boundaries until there is runtime pressure to split.
- Use local compose for realistic development.

### Phase 2: Service Extraction

- Containerize `api-gateway`, `agent-orchestrator`, `memory-service`, and `feed-service`.
- Add NATS JetStream event delivery and outbox workers.
- Keep Postgres as source of truth.
- Add MongoDB for feed and agent documents.

### Phase 3: Production Scale

- Move to Kubernetes or a managed container platform.
- Put cloud load balancer, Gateway API/Ingress, and WAF in front of gateway.
- Move databases to managed services/private networking.
- Add Qdrant/Neo4j only when query evidence requires it.
- Add OpenTelemetry collector, traces, metrics, logs, SLOs, and alerts.

## Source Basis

- Turborepo documentation: https://turborepo.com/repo/docs
- Nx concepts, useful if the repo becomes more complex/polyglot: https://nx.dev/docs/concepts
- Kubernetes Service load balancer model: https://kubernetes.io/docs/concepts/services-networking/service/
- Kubernetes Ingress: https://kubernetes.io/docs/concepts/services-networking/ingress/
- Kubernetes Gateway API: https://kubernetes.io/docs/concepts/services-networking/gateway/
- MongoDB schema design process: https://www.mongodb.com/docs/manual/data-modeling/schema-design-process/
- PostgreSQL partitioning: https://www.postgresql.org/docs/current/ddl-partitioning.html
- OpenTelemetry documentation: https://opentelemetry.io/docs/
