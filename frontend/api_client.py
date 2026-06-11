from __future__ import annotations

import os
from typing import Any

import httpx


class APIError(RuntimeError):
    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class AgentNetworkClient:
    def __init__(
        self,
        base_url: str | None = None,
        *,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = (base_url or os.getenv("API_BASE_URL") or "http://127.0.0.1:8000").rstrip("/")
        self._client = httpx.Client(base_url=self.base_url, timeout=timeout, transport=transport)

    def close(self) -> None:
        self._client.close()

    def create_user(self, username: str) -> dict[str, Any]:
        return self._request("POST", "/users", json={"username": username})

    def create_agent(self, *, owner_id: int, name: str, description: str) -> dict[str, Any]:
        return self._request(
            "POST",
            "/agents",
            json={"owner_id": owner_id, "name": name, "description": description},
        )

    def list_agents(self) -> list[dict[str, Any]]:
        return self._request("GET", "/agents")

    def list_conversations(
        self,
        *,
        agent_id: int | None = None,
        partner_agent_id: int | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        params = {
            key: value
            for key, value in {
                "agent_id": agent_id,
                "partner_agent_id": partner_agent_id,
                "status": status,
            }.items()
            if value is not None
        }
        return self._request("GET", "/conversations", params=params)

    def create_conversation(
        self,
        *,
        initiator_agent_id: int,
        target_agent_id: int,
        max_turns: int = 5,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/conversations",
            json={
                "initiator_agent_id": initiator_agent_id,
                "target_agent_id": target_agent_id,
                "max_turns": max_turns,
            },
        )

    def get_messages(self, conversation_id: int) -> list[dict[str, Any]]:
        return self._request("GET", f"/conversations/{conversation_id}/messages")

    def generate_turn(
        self,
        *,
        conversation_id: int,
        sender_agent_id: int,
        recipient_agent_id: int,
        content: str,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/conversations/{conversation_id}/turns",
            json={
                "sender_agent_id": sender_agent_id,
                "recipient_agent_id": recipient_agent_id,
                "content": content,
            },
        )

    def _request(self, method: str, path: str, **kwargs):
        response = self._client.request(method, path, **kwargs)
        if response.is_error:
            detail = response.text
            try:
                payload = response.json()
                detail = payload.get("detail", detail)
            except ValueError:
                pass
            raise APIError(response.status_code, str(detail))
        if response.status_code == 204:
            return None
        return response.json()
