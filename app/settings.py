from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency is declared, this keeps imports defensive.
    load_dotenv = None

if load_dotenv is not None:
    load_dotenv()


def _int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return int(value)


def _bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value.lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    database_url: str = "sqlite:///./agent_network.db"
    llm_model: str = "openai:gpt-4o-mini"
    default_max_turns: int = 5
    default_history_limit: int = 20
    agent_request_limit: int = 1
    opik_enabled: bool = False
    opik_api_key: str | None = None
    opik_workspace: str = "default"
    opik_project_name: str | None = None
    opik_otlp_endpoint: str = "https://www.comet.com/opik/api/v1/private/otel"
    opik_capture_all: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./agent_network.db"),
        llm_model=os.getenv("LLM_MODEL", "openai:gpt-4o-mini"),
        default_max_turns=_int_env("DEFAULT_MAX_TURNS", 5),
        default_history_limit=_int_env("DEFAULT_HISTORY_LIMIT", 20),
        agent_request_limit=_int_env("AGENT_REQUEST_LIMIT", 1),
        opik_enabled=_bool_env("OPIK_ENABLED", False),
        opik_api_key=os.getenv("OPIK_API_KEY"),
        opik_workspace=os.getenv("OPIK_WORKSPACE", "default"),
        opik_project_name=os.getenv("OPIK_PROJECT_NAME"),
        opik_otlp_endpoint=os.getenv(
            "OPIK_OTLP_ENDPOINT",
            "https://www.comet.com/opik/api/v1/private/otel",
        ),
        opik_capture_all=_bool_env("OPIK_CAPTURE_ALL", True),
    )
