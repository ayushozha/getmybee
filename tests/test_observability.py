from __future__ import annotations

import sys
from types import ModuleType

import pytest

from app import observability
from app.observability import configure_observability
from app.settings import Settings


class FakeLogfire(ModuleType):
    def __init__(self) -> None:
        super().__init__("logfire")
        self.configured = False
        self.capture_all: bool | None = None

    def configure(self, *, send_to_logfire: bool) -> None:
        self.configured = send_to_logfire is False

    def instrument_httpx(self, *, capture_all: bool) -> None:
        self.capture_all = capture_all


@pytest.fixture(autouse=True)
def reset_observability(monkeypatch):
    monkeypatch.setattr(observability, "_configured", False)
    for key in (
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_HEADERS",
        "OTEL_METRICS_EXPORTER",
    ):
        monkeypatch.delenv(key, raising=False)
    yield
    monkeypatch.setattr(observability, "_configured", False)


def test_configure_observability_is_noop_when_opik_disabled(monkeypatch):
    monkeypatch.setitem(sys.modules, "logfire", FakeLogfire())

    configure_observability(Settings(opik_enabled=False))

    assert "OTEL_EXPORTER_OTLP_HEADERS" not in observability.os.environ


def test_configure_observability_maps_opik_settings_to_otel(monkeypatch):
    fake_logfire = FakeLogfire()
    monkeypatch.setitem(sys.modules, "logfire", fake_logfire)

    configure_observability(
        Settings(
            opik_enabled=True,
            opik_api_key="opik-key",
            opik_workspace="research",
            opik_project_name="agent-network",
            opik_capture_all=False,
        )
    )

    assert observability.os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] == (
        "https://www.comet.com/opik/api/v1/private/otel"
    )
    assert observability.os.environ["OTEL_METRICS_EXPORTER"] == "none"
    assert observability.os.environ["OTEL_EXPORTER_OTLP_HEADERS"] == (
        "Authorization=opik-key,Comet-Workspace=research,projectName=agent-network"
    )
    assert fake_logfire.configured is True
    assert fake_logfire.capture_all is False


def test_configure_observability_requires_opik_credentials():
    with pytest.raises(RuntimeError, match="OPIK_ENABLED requires"):
        configure_observability(Settings(opik_enabled=True, opik_api_key=None))
