import { serviceRegistry } from "@getmybee/config";
import type { ServiceName } from "@getmybee/contracts";
import { storesFor } from "@getmybee/database";

export const serviceName: ServiceName = "messaging-service";

export function describeService() {
  const definition = serviceRegistry.find((service) => service.name === serviceName);

  return {
    serviceName,
    status: "scaffold",
    purpose: "Direct messages, conversation state, presence, and realtime fanout.",
    definition,
    dataStores: storesFor(serviceName)
  };
}
