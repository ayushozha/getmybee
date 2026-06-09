export const serviceNames = [
  "api-gateway",
  "identity-service",
  "content-service",
  "graph-service",
  "feed-service",
  "agent-orchestrator",
  "memory-service",
  "messaging-service",
  "moderation-service",
  "notification-service",
  "analytics-service"
] as const;

export type ServiceName = (typeof serviceNames)[number];

export type EventEnvelope<TPayload extends Record<string, unknown>> = {
  id: string;
  type: DomainEventType;
  version: number;
  occurredAt: string;
  producer: ServiceName;
  tenantId: string;
  actorId?: string;
  correlationId: string;
  causationId?: string;
  payload: TPayload;
};

export const eventTypes = {
  accountCreated: "identity.account.created",
  profileUpdated: "identity.profile.updated",
  postCreated: "content.post.created",
  postPublished: "content.post.published",
  mediaUploaded: "content.media.uploaded",
  followCreated: "graph.follow.created",
  followRemoved: "graph.follow.removed",
  feedItemRanked: "feed.item.ranked",
  agentRunRequested: "agent.run.requested",
  agentRunCompleted: "agent.run.completed",
  memoryWritten: "memory.item.written",
  moderationDecisionCreated: "moderation.decision.created",
  notificationRequested: "notification.requested",
  analyticEventRecorded: "analytics.event.recorded"
} as const;

export type DomainEventType = (typeof eventTypes)[keyof typeof eventTypes];

export type Visibility = "public" | "followers" | "private" | "team";

export type PostStatus = "draft" | "queued" | "published" | "archived" | "removed";

export type AgentRunStatus =
  | "queued"
  | "planning"
  | "running"
  | "waiting_for_tool"
  | "waiting_for_human"
  | "completed"
  | "failed"
  | "cancelled";

export type AgentTaskKind =
  | "content_draft"
  | "reply_suggestion"
  | "audience_research"
  | "feed_curator"
  | "moderation_review"
  | "campaign_planner"
  | "customer_support";

export type AccountRef = {
  id: string;
  handle: string;
  displayName: string;
};

export type PostRef = {
  id: string;
  authorId: string;
  status: PostStatus;
  visibility: Visibility;
};

export type AgentRunRequestedPayload = {
  runId: string;
  taskKind: AgentTaskKind;
  requestedBy: string;
  targetAccountId: string;
  inputRef: {
    source: "post" | "conversation" | "campaign" | "manual" | "webhook";
    id: string;
  };
  policyProfile: "default" | "strict" | "brand_safe" | "human_required";
};

export type MemoryItemWrittenPayload = {
  memoryId: string;
  ownerId: string;
  scope: "user" | "team" | "agent" | "tenant";
  store: "postgres_pgvector" | "qdrant" | "mongodb" | "neo4j" | "external";
  retentionClass: "ephemeral" | "session" | "long_term" | "legal_hold";
};

export type ModerationDecisionPayload = {
  decisionId: string;
  subjectType: "post" | "media" | "profile" | "message" | "agent_output";
  subjectId: string;
  outcome: "allow" | "limit" | "remove" | "escalate";
  decidedBy: "policy" | "model" | "human";
};
