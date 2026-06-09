import { serviceRegistry } from "@getmybee/config";
import type { ModerationDecisionPayload, ServiceName } from "@getmybee/contracts";
import { eventTypes } from "@getmybee/contracts";
import { storesFor } from "@getmybee/database";

export const serviceName: ServiceName = "moderation-service";

export function describeService() {
  const definition = serviceRegistry.find((service) => service.name === serviceName);

  return {
    serviceName,
    status: "scaffold",
    purpose: "Policy evaluation, model review, human escalation, appeals, and safety audit log.",
    definition,
    dataStores: storesFor(serviceName)
  };
}

export function createModerationDecision(payload: ModerationDecisionPayload) {
  return {
    type: eventTypes.moderationDecisionCreated,
    version: 1,
    producer: serviceName,
    payload
  };
}
