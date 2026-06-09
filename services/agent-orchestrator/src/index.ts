import { serviceRegistry } from "@getmybee/config";
import type { AgentRunRequestedPayload, ServiceName } from "@getmybee/contracts";
import { eventTypes } from "@getmybee/contracts";
import { storesFor } from "@getmybee/database";

export const serviceName: ServiceName = "agent-orchestrator";

export function describeService() {
  const definition = serviceRegistry.find((service) => service.name === serviceName);

  return {
    serviceName,
    status: "scaffold",
    purpose: "Agent planning, run state, tool calls, model gateway usage, and human handoff.",
    definition,
    dataStores: storesFor(serviceName)
  };
}

export function createAgentRunRequested(payload: AgentRunRequestedPayload) {
  return {
    type: eventTypes.agentRunRequested,
    version: 1,
    producer: serviceName,
    payload
  };
}
