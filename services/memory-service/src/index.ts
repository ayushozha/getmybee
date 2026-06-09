import { serviceRegistry } from "@getmybee/config";
import type { MemoryItemWrittenPayload, ServiceName } from "@getmybee/contracts";
import { eventTypes } from "@getmybee/contracts";
import { storesFor } from "@getmybee/database";

export const serviceName: ServiceName = "memory-service";

export function describeService() {
  const definition = serviceRegistry.find((service) => service.name === serviceName);

  return {
    serviceName,
    status: "scaffold",
    purpose: "Agent memory writes, embedding retrieval, vector indexes, and graph memory links.",
    definition,
    dataStores: storesFor(serviceName)
  };
}

export function createMemoryWritten(payload: MemoryItemWrittenPayload) {
  return {
    type: eventTypes.memoryWritten,
    version: 1,
    producer: serviceName,
    payload
  };
}
