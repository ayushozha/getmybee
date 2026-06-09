import { context, SpanStatusCode, trace } from "@opentelemetry/api";
import type { ServiceName } from "@getmybee/contracts";

export function getServiceTracer(serviceName: ServiceName) {
  return trace.getTracer(`getmybee/${serviceName}`);
}

export async function withServiceSpan<T>(
  serviceName: ServiceName,
  spanName: string,
  run: () => Promise<T>
): Promise<T> {
  const tracer = getServiceTracer(serviceName);
  const span = tracer.startSpan(spanName);

  return context.with(trace.setSpan(context.active(), span), async () => {
    try {
      const result = await run();
      span.setStatus({ code: SpanStatusCode.OK });
      return result;
    } catch (error) {
      span.recordException(error as Error);
      span.setStatus({
        code: SpanStatusCode.ERROR,
        message: error instanceof Error ? error.message : "Unknown error"
      });
      throw error;
    } finally {
      span.end();
    }
  });
}
