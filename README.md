# GetMyBee

![Status](https://img.shields.io/badge/status-architecture%20scaffold-blue)
![Monorepo](https://img.shields.io/badge/monorepo-pnpm%20%2B%20turbo-black)
![Backend](https://img.shields.io/badge/backend-InsForge%20%2B%20PostgreSQL-green)
![Datastores](https://img.shields.io/badge/datastores-PostgreSQL%20%7C%20MongoDB%20%7C%20Vector%20%7C%20Graph-purple)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)

GetMyBee is a scaffold for a social media platform built for human users and AI agents. The platform is designed around a monorepo that can start as a simple TypeScript workspace and grow into independently deployable microservices with service-owned data, agentic memory, realtime social workflows, and production-ready infrastructure boundaries.

Core surfaces: social posting, feeds, social graph, direct messaging, moderation, agent orchestration, long-term memory, analytics, notifications, and admin operations.

## Table of Contents

- [Status](#status)
- [Package and Pattern Decision](#package-and-pattern-decision)
- [Architecture](#architecture)
- [Load Balancer Placement](#load-balancer-placement)
- [Repository Map](#repository-map)
- [Services](#services)
- [Data Architecture](#data-architecture)
- [Agentic Databases and Memory](#agentic-databases-and-memory)
- [Local Development](#local-development)
- [Environment Variables](#environment-variables)
- [Contracts](#contracts)
- [Deployment Pattern](#deployment-pattern)
- [Security and Privacy](#security-and-privacy)
- [Validation](#validation)
- [Roadmap](#roadmap)
- [Source Basis](#source-basis)
- [License](#license)

## Status

| Area | Status | Notes |
| --- | --- | --- |
| Monorepo workspace | Scaffolded | `pnpm`, `turbo`, TypeScript base config, shared packages. |
| Web app | Placeholder | `apps/web` documents the intended boundary, no UI runtime selected yet. |
| Admin app | Placeholder | `apps/admin` documents admin/security boundary. |
| Microservices | Scaffolded | Service packages exist with typed entrypoints and ownership metadata. |
| PostgreSQL schema | Scaffolded | Initial SQL migration creates core schemas and tables. |
| MongoDB model | Documented | Collections and ownership rules are documented. |
| Vector memory | Scaffolded | pgvector default plus Qdrant escalation path. |
| Graph memory | Scaffolded | Neo4j constraints and graph relationship examples. |
| Local infrastructure | Scaffolded | Docker Compose for Postgres, MongoDB, Redis, NATS, Qdrant, Neo4j, OTel collector. |
| Kubernetes ingress/LB | Scaffolded | Gateway API and HTTPRoute examples under `infra/kubernetes`. |
| InsForge backend | Existing project note | `AGENTS.md` identifies project `data_collect` at `https://sxdmb7iu.us-east.insforge.app`. |
| Production deployment | Not implemented | Terraform is a placeholder for provider-specific resources. |
| License | Missing | No license file is currently checked in. |

## Package and Pattern Decision

Current repo truth:

- This checkout started with `AGENTS.md`, `.env`, `.gitignore`, and `.insforge/project.json`.
- It was not a Git repository when this scaffold was created.
- `AGENTS.md` says the project uses InsForge for Postgres-backed backend capabilities, auth, storage, edge functions, realtime, AI gateway, and payments.

Choice:

- Use `pnpm` workspaces plus `turbo` for the first monorepo scaffold.
- Use TypeScript packages for contracts, config, data ownership maps, and observability helpers.
- Use InsForge/PostgreSQL as the first backend system of record.
- Add MongoDB, Redis, NATS, Qdrant, and Neo4j as local scaffold infrastructure, not mandatory production commitments.

Rejected for now:

- Nx: good for larger integrated workspaces and deeper project graph governance, but heavier than this empty starting point needs.
- Bazel: strong at very large polyglot scale, but premature here.
- One database for everything: simpler at first, but weak for agent memory, social feed read models, and graph traversal once those workloads diverge.

Validation plan:

- `pnpm install`
- `pnpm scaffold:check`
- `pnpm typecheck`
- `pnpm build`
- `docker compose -f infra/compose/docker-compose.local.yml config`

## Architecture

```mermaid
flowchart TB
  Client["Web, Admin, Agent Clients"] --> Edge["DNS / CDN / WAF / Load Balancer"]
  Edge --> Gateway["api-gateway"]

  Gateway --> Identity["identity-service"]
  Gateway --> Content["content-service"]
  Gateway --> Feed["feed-service"]
  Gateway --> Messaging["messaging-service"]
  Gateway --> Agent["agent-orchestrator"]
  Gateway --> Admin["moderation-service"]

  Identity --> PG["PostgreSQL / InsForge"]
  Content --> PG
  Messaging --> PG
  Agent --> PG
  Admin --> PG

  Content --> Storage["InsForge Storage or S3-compatible object storage"]
  Content --> Mongo["MongoDB document store"]
  Feed --> Mongo
  Feed --> Redis["Redis cache"]

  Agent --> Memory["memory-service"]
  Memory --> Vector["pgvector first, Qdrant when needed"]
  Memory --> Graph["Neo4j optional graph memory"]
  Memory --> Mongo

  Content --> Bus["NATS or managed event bus"]
  Identity --> Bus
  GraphService["graph-service"] --> Bus
  Bus --> Feed
  Bus --> Agent
  Bus --> Analytics["analytics-service"]
  Bus --> Notifications["notification-service"]

  OTel["OpenTelemetry collector"] --> Logs["Logs, traces, metrics backend"]
  Gateway -. telemetry .-> OTel
  Agent -. telemetry .-> OTel
  Memory -. telemetry .-> OTel
```

The architecture uses service-owned data. Services can share contracts and types, but they should not share write access to the same tables or collections.

## Load Balancer Placement

The load balancer is not a microservice and not a workspace package. It lives in infrastructure.

This repo should store load balancer configuration, route rules, and deployment manifests under `infra/`, but the running load balancer belongs to the cloud provider, Kubernetes Gateway/Ingress implementation, or managed app platform.

Recommended production placement:

```text
Internet
  -> DNS
  -> CDN/WAF
  -> Cloud L7 load balancer
  -> Kubernetes Gateway API or Ingress controller
  -> api-gateway
  -> internal services over private networking
  -> private databases/event bus
```

For InsForge/Fly/Vercel-style early deployment, the platform edge often provides the external load-balancing layer. For Kubernetes, use a cloud load balancer in front of a Gateway API or Ingress controller. For local development, Docker port mapping is enough unless you specifically need to test routing behavior.

## Repository Map

```text
.
|-- apps/
|   |-- web/                         User-facing web app placeholder.
|   `-- admin/                       Internal admin app placeholder.
|-- services/
|   |-- api-gateway/                 Public API boundary.
|   |-- identity-service/            Accounts, profiles, auth-adjacent domain.
|   |-- content-service/             Posts, media, drafts, publishing.
|   |-- graph-service/               Follows, blocks, social graph.
|   |-- feed-service/                Timeline materialization and ranking read models.
|   |-- agent-orchestrator/          Agent runs, tool calls, human handoff.
|   |-- memory-service/              Semantic, document, and graph memory.
|   |-- messaging-service/           DMs, conversations, presence.
|   |-- moderation-service/          Policy checks, decisions, appeals.
|   |-- notification-service/        Email, push, in-app notifications.
|   `-- analytics-service/           Product events, agent metrics, rollups.
|-- packages/
|   |-- contracts/                   Shared event and domain types.
|   |-- config/                      Service registry and environment helpers.
|   |-- database/                    Data ownership map.
|   `-- observability/               OpenTelemetry helper.
|-- contracts/
|   |-- openapi/                     External API contract scaffold.
|   `-- asyncapi/                    Domain event contract scaffold.
|-- db/
|   |-- postgres/                    SQL migrations and Postgres notes.
|   |-- mongodb/                     Collection ownership notes.
|   |-- vector/                      Agent memory store notes.
|   `-- graph/                       Neo4j graph schema scaffold.
|-- infra/
|   |-- compose/                     Local infrastructure compose file.
|   |-- kubernetes/                  Gateway API and service manifests.
|   |-- observability/               OpenTelemetry collector config.
|   `-- terraform/                   Cloud infrastructure placeholder.
|-- docs/architecture/               Full architecture pattern.
|-- scripts/                         Repo validation scripts.
|-- package.json
|-- pnpm-workspace.yaml
|-- turbo.json
`-- tsconfig.base.json
```

## Services

| Service | Responsibility | Owns writes to | Publishes | Subscribes |
| --- | --- | --- | --- | --- |
| `api-gateway` | External API, request auth context, rate limits, BFF routes | None | `analytics.event.recorded` | None |
| `identity-service` | Accounts, profiles, tenants, sessions | `identity.*`, InsForge Auth | `identity.account.created`, `identity.profile.updated` | None |
| `content-service` | Posts, media, drafts, publishing | `content.*`, `content_drafts` | `content.post.created`, `content.post.published`, `content.media.uploaded` | `moderation.decision.created` |
| `graph-service` | Follow/block graph and graph-derived recommendations | `social_graph.*` | `graph.follow.created`, `graph.follow.removed` | `identity.account.created` |
| `feed-service` | Feeds, ranking snapshots, read models | `feed_items`, `timeline_snapshots`, Redis cache | `feed.item.ranked` | Content and graph events |
| `agent-orchestrator` | Agent planning, runs, tool calls, model gateway use | `agents.runs`, `agents.tool_calls`, agent documents | `agent.run.requested`, `agent.run.completed` | Content and moderation events |
| `memory-service` | Embeddings, memory docs, retrieval policy, graph memory | `agents.memories`, vector collections, memory docs | `memory.item.written` | Agent and content events |
| `messaging-service` | Conversations, DMs, presence, realtime fanout | `messaging.*` | `notification.requested` | None |
| `moderation-service` | Policy, model review, human escalation, appeals | `moderation.*`, evidence docs | `moderation.decision.created` | Content, media, agent output events |
| `notification-service` | Email, push, in-app notification dispatch | Notification tables and queues | `analytics.event.recorded` | `notification.requested` |
| `analytics-service` | Events, funnels, metrics, rollups | `analytics.*` | None | `analytics.event.recorded` |

## Data Architecture

### PostgreSQL

PostgreSQL is the default transactional source of truth. Use it for identities, posts, social graph edges, moderation decisions, agent run state, messaging records, and append-only events.

Local scaffold:

- Compose service: `postgres`
- Image: `pgvector/pgvector:pg17`
- Host port: `55432`
- Migration: `db/postgres/migrations/000001_init_social_agent_platform.sql`

### MongoDB

MongoDB is for flexible documents and read models:

- Content drafts with evolving structure.
- Feed materialization documents.
- Agent run traces and large tool summaries.
- Moderation evidence bundles.
- Memory document sidecars.

Local scaffold:

- Compose service: `mongodb`
- Host port: `27018`
- Notes: `db/mongodb/collections.md`

### Redis

Redis is for short-lived operational state:

- Rate limits.
- Presence.
- Cache.
- Idempotency keys.
- Queue coordination where persistence is not the source of truth.

### NATS

NATS JetStream is the local event bus scaffold. It gives the monorepo a concrete eventing boundary without committing to Kafka-scale infrastructure before there is evidence.

### Object Storage

Use InsForge Storage or S3-compatible storage for media, generated assets, transcripts, and large agent artifacts. Persist both object `url` and storage `key`, matching the existing InsForge instruction in `AGENTS.md`.

## Agentic Databases and Memory

Agent systems should not use one undifferentiated memory table.

| Memory type | Default | When to add another database |
| --- | --- | --- |
| Ephemeral scratch state | In-process or Redis | Usually never. Keep TTL short. |
| Run/session state | PostgreSQL | Add MongoDB sidecars for large traces and tool summaries. |
| Semantic memory | PostgreSQL pgvector | Add Qdrant when vector recall, latency, or multi-index needs exceed Postgres. |
| Document memory | MongoDB | Use when memory documents vary by agent/task/source. |
| Relationship memory | PostgreSQL joins | Add Neo4j when deep traversals and explainable graph paths matter. |
| Evaluation memory | PostgreSQL plus object storage | Add warehouse when evaluation and analytics volume grows. |

Hard rule: agent memory must preserve tenant boundaries, retention classes, and deletion semantics. Do not let vector stores become ungoverned copies of private user data.

## Local Development

Prerequisites:

- Node.js 24.x or compatible modern Node runtime.
- pnpm 10.x.
- Docker Desktop for local infrastructure.
- InsForge CLI through `npx @insforge/cli` when working against the linked backend.

Install workspace dependencies:

```powershell
corepack enable
pnpm install
```

Validate the scaffold:

```powershell
pnpm scaffold:check
pnpm typecheck
pnpm build
```

Start local infrastructure:

```powershell
pnpm infra:up
```

Stop local infrastructure:

```powershell
pnpm infra:down
```

Inspect local compose config without starting containers:

```powershell
docker compose -f infra/compose/docker-compose.local.yml config
```

## Environment Variables

Start from `.env.example`. Keep real values in `.env` or framework-specific local env files.

| Variable | Scope | Purpose |
| --- | --- | --- |
| `INSFORGE_URL` | Server/client depending on key | Base URL for the linked InsForge backend. |
| `INSFORGE_ANON_KEY` | User-scoped client | Public anon key for user-scoped SDK access. |
| `INSFORGE_API_KEY` | Server-only | Full-access admin key. Never expose to frontend code. |
| `DATABASE_URL` | Server-only/local | Local Postgres connection. |
| `MONGODB_URI` | Server-only/local | Local MongoDB connection. |
| `REDIS_URL` | Server-only/local | Local Redis cache connection. |
| `NATS_URL` | Server-only/local | Local NATS event bus URL. |
| `QDRANT_URL` | Server-only/local | Local vector database endpoint. |
| `NEO4J_URI` | Server-only/local | Local graph database endpoint. |
| `OPENROUTER_API_KEY` | Server-only | Model gateway/provider key when not using platform-managed AI calls. |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Server-only | OpenTelemetry collector endpoint. |

## Contracts

Contracts live outside service implementation so service boundaries remain explicit.

- OpenAPI scaffold: `contracts/openapi/getmybee-api.yaml`
- AsyncAPI scaffold: `contracts/asyncapi/social-events.yaml`
- TypeScript event/domain types: `packages/contracts/src/index.ts`

When a service changes a public endpoint or event payload, update the contract first or in the same change.

## Deployment Pattern

### Early InsForge-first deployment

Use InsForge for:

- Postgres-backed database.
- Auth.
- Storage.
- Realtime where it fits.
- Edge functions.
- AI gateway.
- Payments if enabled.

Use managed frontend deployment for `apps/web` and keep service extraction minimal.

### Containerized microservices

When runtime pressure requires it:

- Containerize `api-gateway`, `agent-orchestrator`, `memory-service`, and `feed-service` first.
- Keep other domains as packages or lightweight services until load, ownership, or compliance require separation.
- Use NATS or a managed event bus for asynchronous workflows.

### Kubernetes

Use the repo manifests as a starting point:

- `infra/kubernetes/gateway/gateway.yaml`
- `infra/kubernetes/gateway/http-routes.yaml`
- `infra/kubernetes/services/api-gateway.service.yaml`

Databases should be managed services or private stateful infrastructure, not public services in the application namespace.

## Security and Privacy

- `.env`, `.env.*`, and `.insforge/` are ignored and must stay out of version control.
- Do not hardcode keys in app code.
- `INSFORGE_API_KEY` is server-only.
- Use RLS when exposing direct user-scoped SDK paths.
- Use service-to-service authentication for internal APIs.
- Use tenant IDs in every durable user, content, memory, and event record.
- Keep moderation decisions auditable.
- Keep agent tool calls traceable.
- Require human confirmation for high-risk agent actions such as publishing, deleting, payment changes, account actions, or external messaging until a policy system is in place.
- Implement deletion and retention rules across Postgres, MongoDB, vector stores, object storage, and graph stores together.

## Validation

Run these after changing the scaffold:

```powershell
pnpm scaffold:check
pnpm typecheck
pnpm build
docker compose -f infra/compose/docker-compose.local.yml config
```

When changing InsForge backend state, follow the project instruction in `AGENTS.md`:

```powershell
npx @insforge/cli whoami
npx @insforge/cli current
npx @insforge/cli metadata --json
```

Use InsForge migrations for schema changes and branch first for risky backend changes.

## Roadmap

Near-term:

- Choose the web framework for `apps/web`.
- Implement `api-gateway` health checks and auth context.
- Implement identity/profile flow through InsForge.
- Implement post draft and publish flow.
- Wire the outbox to NATS.
- Add basic feed materialization.
- Add moderation decision workflow.

Next:

- Add agent run queue and human approval states.
- Implement memory write/retrieval policies.
- Add pgvector retrieval path.
- Add OpenTelemetry SDK initialization in each runtime service.
- Add service-to-service auth.
- Add CI for typecheck, build, contract validation, and compose config validation.

Later:

- Move high-pressure services to containers.
- Add managed MongoDB/Redis/vector/graph services only when usage justifies them.
- Add Kubernetes Gateway API deployment.
- Add Terraform provider modules for DNS, WAF, load balancer, cluster, databases, secrets, and observability.

## Source Basis

Architecture and package choices were checked against current official sources:

- Turborepo documentation: https://turborepo.com/repo/docs
- Nx concepts, for future larger workspace governance: https://nx.dev/docs/concepts
- Kubernetes Service and `LoadBalancer`: https://kubernetes.io/docs/concepts/services-networking/service/
- Kubernetes Ingress: https://kubernetes.io/docs/concepts/services-networking/ingress/
- Kubernetes Gateway API: https://kubernetes.io/docs/concepts/services-networking/gateway/
- MongoDB schema design process: https://www.mongodb.com/docs/manual/data-modeling/schema-design-process/
- PostgreSQL partitioning: https://www.postgresql.org/docs/current/ddl-partitioning.html
- OpenTelemetry documentation: https://opentelemetry.io/docs/
- InsForge project context: `AGENTS.md`

## License

No license file is currently checked in. Add a `LICENSE` file before publishing or accepting outside contributions.
