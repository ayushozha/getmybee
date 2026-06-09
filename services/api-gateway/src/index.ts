import { serviceRegistry } from "@getmybee/config";
import type { ServiceName } from "@getmybee/contracts";
import { storesFor } from "@getmybee/database";

export const serviceName: ServiceName = "api-gateway";

export function describeService() {
  const definition = serviceRegistry.find((service) => service.name === serviceName);

  return {
    serviceName,
    status: "scaffold",
    purpose: "External API boundary, auth context, rate limits, and request routing.",
    definition,
    dataStores: storesFor(serviceName)
  };
}

if (process.env.RUN_SERVICE_DIRECTLY === "true") {
  console.log(JSON.stringify(describeService(), null, 2));
}
