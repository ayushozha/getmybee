from __future__ import annotations

import json

import httpx
import pytest

from frontend.api_client import APIError, AgentNetworkClient


def test_client_lists_agents_with_expected_path():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=[{"id": 1, "name": "Researcher"}])

    client = AgentNetworkClient(
        base_url="http://testserver",
        transport=httpx.MockTransport(handler),
    )

    agents = client.list_agents()

    assert agents == [{"id": 1, "name": "Researcher"}]
    assert requests[0].method == "GET"
    assert requests[0].url.path == "/agents"


def test_client_filters_conversations_for_agent_pair():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=[])

    client = AgentNetworkClient(
        base_url="http://testserver",
        transport=httpx.MockTransport(handler),
    )

    client.list_conversations(agent_id=2, partner_agent_id=1, status="active")

    assert requests[0].url.path == "/conversations"
    assert dict(requests[0].url.params) == {
        "agent_id": "2",
        "partner_agent_id": "1",
        "status": "active",
    }


def test_client_raises_api_error_detail():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(409, json={"detail": "Conversation is not active."})

    client = AgentNetworkClient(
        base_url="http://testserver",
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(APIError) as exc_info:
        client.generate_turn(
            conversation_id=1,
            sender_agent_id=1,
            recipient_agent_id=2,
            content="Hello",
        )

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Conversation is not active."


def test_client_create_agent_payload():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(201, json={"id": 1})

    client = AgentNetworkClient(
        base_url="http://testserver",
        transport=httpx.MockTransport(handler),
    )

    client.create_agent(owner_id=3, name="Planner", description="Plans")

    assert requests[0].url.path == "/agents"
    assert json.loads(requests[0].content) == {
        "owner_id": 3,
        "name": "Planner",
        "description": "Plans",
    }
