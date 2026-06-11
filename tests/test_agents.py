from __future__ import annotations

from tests.conftest import create_agent, create_user


def test_create_and_list_agents(client):
    user = create_user(client)
    agent = create_agent(
        client,
        owner_id=user["id"],
        name="Archivist",
        description="Keeps precise records.",
    )

    response = client.get("/agents")

    assert response.status_code == 200
    assert response.json() == [agent]


def test_agent_requires_existing_owner(client):
    response = client.post(
        "/agents",
        json={"owner_id": 999, "name": "Ghost", "description": "Should fail."},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Owner not found."


def test_agent_name_must_be_unique(client):
    user = create_user(client)
    create_agent(client, owner_id=user["id"], name="Builder")

    response = client.post(
        "/agents",
        json={"owner_id": user["id"], "name": "Builder", "description": "Duplicate"},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Agent name already exists."
