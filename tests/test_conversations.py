from __future__ import annotations

from tests.conftest import create_agent, create_agent_pair


def test_create_conversation_reuses_active_pair(client):
    _, first, second = create_agent_pair(client)
    payload = {
        "initiator_agent_id": first["id"],
        "target_agent_id": second["id"],
        "max_turns": 5,
    }

    first_response = client.post("/conversations", json=payload)
    second_response = client.post("/conversations", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 201
    assert second_response.json()["id"] == first_response.json()["id"]


def test_conversation_rejects_same_agent(client):
    _, first, _ = create_agent_pair(client)

    response = client.post(
        "/conversations",
        json={"initiator_agent_id": first["id"], "target_agent_id": first["id"]},
    )

    assert response.status_code == 400


def test_conversation_rejects_missing_external_agent_id(client):
    _, first, _ = create_agent_pair(client)

    response = client.post(
        "/conversations",
        json={"initiator_agent_id": first["id"], "target_agent_id": 999},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Agent not found in the internal network."


def test_list_conversations_finds_pair_in_either_order(client):
    _, first, second = create_agent_pair(client)
    created = client.post(
        "/conversations",
        json={"initiator_agent_id": first["id"], "target_agent_id": second["id"]},
    ).json()

    response = client.get(
        "/conversations",
        params={
            "agent_id": second["id"],
            "partner_agent_id": first["id"],
            "status": "active",
        },
    )

    assert response.status_code == 200
    assert [conversation["id"] for conversation in response.json()] == [created["id"]]


def test_generate_turn_persists_inbound_and_response(client, fake_runner):
    _, first, second = create_agent_pair(client)
    conversation = client.post(
        "/conversations",
        json={"initiator_agent_id": first["id"], "target_agent_id": second["id"]},
    ).json()

    response = client.post(
        f"/conversations/{conversation['id']}/turns",
        json={
            "sender_agent_id": first["id"],
            "recipient_agent_id": second["id"],
            "content": "What should we build first?",
        },
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["message"]["sender_agent_id"] == second["id"]
    assert payload["message"]["content"] == "Planner received: What should we build first?"
    assert payload["conversation"]["turn_count"] == 1
    assert len(fake_runner.calls) == 1
    assert fake_runner.calls[0]["agent_name"] == "Planner"

    messages = client.get(f"/conversations/{conversation['id']}/messages").json()
    assert [message["sequence_number"] for message in messages] == [1, 2]
    assert messages[0]["content"] == "What should we build first?"
    assert messages[1]["content"] == "Planner received: What should we build first?"


def test_generate_turn_passes_prior_memory_context(client, fake_runner):
    _, first, second = create_agent_pair(client)
    conversation = client.post(
        "/conversations",
        json={"initiator_agent_id": first["id"], "target_agent_id": second["id"]},
    ).json()
    client.post(
        f"/conversations/{conversation['id']}/turns",
        json={
            "sender_agent_id": first["id"],
            "recipient_agent_id": second["id"],
            "content": "Initial question",
        },
    )

    response = client.post(
        f"/conversations/{conversation['id']}/turns",
        json={
            "sender_agent_id": second["id"],
            "recipient_agent_id": first["id"],
            "content": "Follow-up",
        },
    )

    assert response.status_code == 200
    assert len(fake_runner.calls) == 2
    context = fake_runner.calls[1]["conversation_context"]
    assert "Conversation so far:" in context
    assert "[Researcher -> Planner] Initial question" in context
    assert "[Planner -> Researcher] Planner received: Initial question" in context


def test_turn_limit_blocks_extra_model_calls(client, fake_runner):
    _, first, second = create_agent_pair(client)
    conversation = client.post(
        "/conversations",
        json={
            "initiator_agent_id": first["id"],
            "target_agent_id": second["id"],
            "max_turns": 1,
        },
    ).json()
    first_turn = client.post(
        f"/conversations/{conversation['id']}/turns",
        json={
            "sender_agent_id": first["id"],
            "recipient_agent_id": second["id"],
            "content": "One turn only",
        },
    )
    assert first_turn.status_code == 200

    blocked = client.post(
        f"/conversations/{conversation['id']}/turns",
        json={
            "sender_agent_id": first["id"],
            "recipient_agent_id": second["id"],
            "content": "Should not run",
        },
    )

    assert blocked.status_code == 409
    assert len(fake_runner.calls) == 1


def test_turn_rejects_agent_outside_conversation(client):
    user, first, second = create_agent_pair(client)
    third = create_agent(client, owner_id=user["id"], name="Observer")
    conversation = client.post(
        "/conversations",
        json={"initiator_agent_id": first["id"], "target_agent_id": second["id"]},
    ).json()

    response = client.post(
        f"/conversations/{conversation['id']}/turns",
        json={
            "sender_agent_id": first["id"],
            "recipient_agent_id": third["id"],
            "content": "Can you join?",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Agent does not belong to this conversation."
