import { serviceRegistry } from "@getmybee/config";
import type { ServiceName } from "@getmybee/contracts";
import { storesFor } from "@getmybee/database";

export const serviceName: ServiceName = "analytics-service";

export function describeService() {
  const definition = serviceRegistry.find((service) => service.name === serviceName);

  return {
    serviceName,
    status: "scaffold",
    purpose: "Append-only product events, agent metrics, rollups, exports, and reporting.",
    definition,
    dataStores: storesFor(serviceName)
  };
}
