import { serviceRegistry } from "@getmybee/config";
import type { ServiceName } from "@getmybee/contracts";
import { storesFor } from "@getmybee/database";

export const serviceName: ServiceName = "notification-service";

export function describeService() {
  const definition = serviceRegistry.find((service) => service.name === serviceName);

  return {
    serviceName,
    status: "scaffold",
    purpose: "Email, push, in-app notification dispatch, dedupe, and delivery state.",
    definition,
    dataStores: storesFor(serviceName)
  };
}
