import type { ServiceName } from "@getmybee/contracts";

export type ServiceDefinition = {
  name: ServiceName;
  port: number;
  owns: string[];
  datastore: string[];
  publishes: string[];
  subscribes: string[];
};

export const localPorts: Record<ServiceName, number> = {
  "api-gateway": 4100,
  "identity-service": 4101,
  "content-service": 4102,
  "graph-service": 4103,
  "feed-service": 4104,
  "agent-orchestrator": 4105,
  "memory-service": 4106,
  "messaging-service": 4107,
  "moderation-service": 4108,
  "notification-service": 4109,
  "analytics-service": 4110
};

export const serviceRegistry: ServiceDefinition[] = [
  {
    name: "api-gateway",
    port: localPorts["api-gateway"],
    owns: ["external REST/GraphQL boundary", "request auth context", "rate limits"],
    datastore: ["none"],
    publishes: ["analytics.event.recorded"],
    subscribes: []
  },
  {
    name: "identity-service",
    port: localPorts["identity-service"],
    owns: ["accounts", "profiles", "sessions", "tenant membership"],
    datastore: ["InsForge auth", "PostgreSQL"],
    publishes: ["identity.account.created", "identity.profile.updated"],
    subscribes: []
  },
  {
    name: "content-service",
    port: localPorts["content-service"],
    owns: ["posts", "media metadata", "drafts", "publishing state"],
    datastore: ["PostgreSQL", "MongoDB", "InsForge Storage"],
    publishes: ["content.post.created", "content.post.published", "content.media.uploaded"],
    subscribes: ["moderation.decision.created"]
  },
  {
    name: "graph-service",
    port: localPorts["graph-service"],
    owns: ["follows", "blocks", "social relationship graph"],
    datastore: ["PostgreSQL", "Neo4j optional"],
    publishes: ["graph.follow.created", "graph.follow.removed"],
    subscribes: ["identity.account.created"]
  },
  {
    name: "feed-service",
    port: localPorts["feed-service"],
    owns: ["timeline materialization", "ranking snapshots", "read models"],
    datastore: ["MongoDB", "Redis"],
    publishes: ["feed.item.ranked"],
    subscribes: ["content.post.published", "graph.follow.created", "graph.follow.removed"]
  },
  {
    name: "agent-orchestrator",
    port: localPorts["agent-orchestrator"],
    owns: ["agent runs", "plans", "tool calls", "human handoff state"],
    datastore: ["PostgreSQL", "MongoDB"],
    publishes: ["agent.run.requested", "agent.run.completed"],
    subscribes: ["content.post.created", "moderation.decision.created"]
  },
  {
    name: "memory-service",
    port: localPorts["memory-service"],
    owns: ["embeddings", "agent memories", "retrieval policies"],
    datastore: ["PostgreSQL pgvector", "Qdrant optional", "MongoDB", "Neo4j optional"],
    publishes: ["memory.item.written"],
    subscribes: ["agent.run.completed", "content.post.published"]
  },
  {
    name: "messaging-service",
    port: localPorts["messaging-service"],
    owns: ["conversations", "messages", "presence", "websocket fanout"],
    datastore: ["PostgreSQL", "Redis", "InsForge Realtime optional"],
    publishes: ["notification.requested"],
    subscribes: []
  },
  {
    name: "moderation-service",
    port: localPorts["moderation-service"],
    owns: ["policy checks", "model review", "appeals", "audit trail"],
    datastore: ["PostgreSQL", "MongoDB"],
    publishes: ["moderation.decision.created"],
    subscribes: ["content.post.created", "content.media.uploaded", "agent.run.completed"]
  },
  {
    name: "notification-service",
    port: localPorts["notification-service"],
    owns: ["email", "push", "in-app notification delivery"],
    datastore: ["PostgreSQL", "Redis"],
    publishes: ["analytics.event.recorded"],
    subscribes: ["notification.requested"]
  },
  {
    name: "analytics-service",
    port: localPorts["analytics-service"],
    owns: ["product events", "agent metrics", "growth funnels", "reporting exports"],
    datastore: ["PostgreSQL", "object storage", "warehouse optional"],
    publishes: [],
    subscribes: ["analytics.event.recorded"]
  }
];

export function requireEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }

  return value;
}

export function optionalEnv(name: string, fallback: string): string {
  return process.env[name] ?? fallback;
}
