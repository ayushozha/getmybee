from __future__ import annotations

import os
from threading import Lock

from app.settings import Settings

_configure_lock = Lock()
_configured = False


def configure_observability(settings: Settings) -> None:
    """Configure optional Opik tracing for PydanticAI through Logfire."""
    global _configured

    if not settings.opik_enabled:
        return

    with _configure_lock:
        if _configured:
            return

        if not settings.opik_api_key and "OTEL_EXPORTER_OTLP_HEADERS" not in os.environ:
            raise RuntimeError("OPIK_ENABLED requires OPIK_API_KEY or OTEL_EXPORTER_OTLP_HEADERS.")

        try:
            import logfire
        except ImportError as exc:
            raise RuntimeError("OPIK_ENABLED requires the logfire package to be installed.") from exc

        os.environ.setdefault("OTEL_EXPORTER_OTLP_ENDPOINT", settings.opik_otlp_endpoint)
        os.environ.setdefault("OTEL_METRICS_EXPORTER", "none")
        if "OTEL_EXPORTER_OTLP_HEADERS" not in os.environ:
            os.environ["OTEL_EXPORTER_OTLP_HEADERS"] = _build_opik_headers(settings)

        logfire.configure(send_to_logfire=False)
        logfire.instrument_httpx(capture_all=settings.opik_capture_all)
        _configured = True


def _build_opik_headers(settings: Settings) -> str:
    headers = [
        f"Authorization={settings.opik_api_key}",
        f"Comet-Workspace={settings.opik_workspace}",
    ]
    if settings.opik_project_name:
        headers.append(f"projectName={settings.opik_project_name}")
    return ",".join(headers)
