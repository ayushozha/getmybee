import type { ServiceName } from "@getmybee/contracts";

export type DataStoreKind =
  | "postgres"
  | "mongodb"
  | "redis"
  | "nats"
  | "pgvector"
  | "qdrant"
  | "neo4j"
  | "object_storage"
  | "warehouse";

export type DataOwnershipRule = {
  owner: ServiceName;
  primaryStore: DataStoreKind;
  replicas: DataStoreKind[];
  tablesOrCollections: string[];
  writePolicy: "single_writer" | "append_only" | "derived_read_model";
};

export const dataOwnership: DataOwnershipRule[] = [
  {
    owner: "identity-service",
    primaryStore: "postgres",
    replicas: [],
    tablesOrCollections: ["identity.accounts", "identity.profiles", "identity.tenant_memberships"],
    writePolicy: "single_writer"
  },
  {
    owner: "content-service",
    primaryStore: "postgres",
    replicas: ["mongodb", "object_storage"],
    tablesOrCollections: ["content.posts", "content.media_assets", "content_drafts"],
    writePolicy: "single_writer"
  },
  {
    owner: "graph-service",
    primaryStore: "postgres",
    replicas: ["neo4j"],
    tablesOrCollections: ["social_graph.follows", "social_graph.blocks", "social_relationships"],
    writePolicy: "single_writer"
  },
  {
    owner: "feed-service",
    primaryStore: "mongodb",
    replicas: ["redis"],
    tablesOrCollections: ["feed_items", "timeline_snapshots", "rank_cache"],
    writePolicy: "derived_read_model"
  },
  {
    owner: "agent-orchestrator",
    primaryStore: "postgres",
    replicas: ["mongodb"],
    tablesOrCollections: ["agents.runs", "agents.tool_calls", "agent_run_documents"],
    writePolicy: "single_writer"
  },
  {
    owner: "memory-service",
    primaryStore: "pgvector",
    replicas: ["qdrant", "neo4j", "mongodb"],
    tablesOrCollections: ["agents.memories", "memory_vectors", "memory_documents", "memory_edges"],
    writePolicy: "single_writer"
  },
  {
    owner: "analytics-service",
    primaryStore: "postgres",
    replicas: ["warehouse", "object_storage"],
    tablesOrCollections: ["analytics.events", "analytics.rollups"],
    writePolicy: "append_only"
  }
];

export function storesFor(owner: ServiceName): DataOwnershipRule[] {
  return dataOwnership.filter((rule) => rule.owner === owner);
}
