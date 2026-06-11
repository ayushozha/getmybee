from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.main import create_app
from app.routes.conversations import get_conversation_service
from app.services.conversation_service import ConversationService
from app.settings import Settings


class FakeAgentRunner:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    async def generate_reply(
        self,
        *,
        agent_name: str,
        agent_description: str,
        conversation_context: str,
        latest_message: str,
    ) -> str:
        self.calls.append(
            {
                "agent_name": agent_name,
                "agent_description": agent_description,
                "conversation_context": conversation_context,
                "latest_message": latest_message,
            }
        )
        return f"{agent_name} received: {latest_message}"


@pytest.fixture
def fake_runner() -> FakeAgentRunner:
    return FakeAgentRunner()


@pytest.fixture
def client(fake_runner: FakeAgentRunner):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    app = create_app(create_tables_on_startup=False)
    settings = Settings(
        database_url="sqlite://",
        llm_model="test-model",
        default_max_turns=5,
        default_history_limit=20,
        agent_request_limit=1,
    )

    def override_get_session():
        with Session(engine) as session:
            yield session

    def override_get_conversation_service():
        with Session(engine) as session:
            yield ConversationService(session=session, settings=settings, runner=fake_runner)

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_conversation_service] = override_get_conversation_service

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def create_user(client: TestClient, username: str = "owner") -> dict:
    response = client.post("/users", json={"username": username})
    assert response.status_code == 201, response.text
    return response.json()


def create_agent(client: TestClient, *, owner_id: int, name: str, description: str = "Helpful") -> dict:
    response = client.post(
        "/agents",
        json={"owner_id": owner_id, "name": name, "description": description},
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_agent_pair(client: TestClient) -> tuple[dict, dict, dict]:
    user = create_user(client)
    first = create_agent(client, owner_id=user["id"], name="Researcher", description="Asks questions")
    second = create_agent(client, owner_id=user["id"], name="Planner", description="Makes plans")
    return user, first, second
