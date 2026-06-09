import { serviceRegistry } from "@getmybee/config";
import type { ServiceName } from "@getmybee/contracts";
import { storesFor } from "@getmybee/database";

export const serviceName: ServiceName = "graph-service";

export function describeService() {
  const definition = serviceRegistry.find((service) => service.name === serviceName);

  return {
    serviceName,
    status: "scaffold",
    purpose: "Follows, blocks, relationship graph, and graph-derived recommendations.",
    definition,
    dataStores: storesFor(serviceName)
  };
}
