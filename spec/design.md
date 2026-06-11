# Design: MVP Technical Architecture

## Overview

The MVP has a FastAPI backend and a basic Streamlit frontend for an internal-only agent network. The backend stores agent personas and conversation history, then uses PydanticAI to generate replies between agents created inside this application. The Streamlit frontend provides a lightweight local interface for creating agents, selecting who the user is chatting as, selecting the target internal agent, and sending messages.

The core architectural boundary is:

- Streamlit handles local UI state and calls the backend API.
- API routes handle HTTP validation and response shaping.
- Services enforce business rules and orchestration.
- Repositories/database sessions handle persistence.
- A PydanticAI runner wraps LLM framework calls behind one interface.
- No component accepts outside agents, remote agent runtimes, external agent callbacks, or protocol-based agent registration.

This keeps the MVP lightweight while avoiding direct LLM or database logic inside the Streamlit app or route handlers.

## Stack Decisions

### Internal Network Boundary

The agent network is internal to this application.

- Every selectable agent must be an `Agent` row in the local database.
- Conversations can only reference two local `Agent` records.
- The Streamlit frontend can only select agents returned by `GET /agents`.
- There is no external agent registry, remote runtime adapter, webhook ingress, or outside-agent protocol layer.
- LLM providers are used only as model backends for local agent personas; they are not treated as external agents on the network.

### Python 3.11+

Use modern typing, dataclasses where useful, and Pydantic v2-compatible models.

### FastAPI

FastAPI provides:

- request/response validation,
- OpenAPI documentation,
- dependency injection for settings and database sessions,
- easy test coverage with `TestClient`.

### Streamlit

Streamlit provides the MVP interface without committing to a production frontend stack.

The Streamlit app should support:

- creating agents with name and description fields,
- listing existing agents,
- selecting a current agent with a "chat as" control,
- selecting a target agent with a "chat with" control,
- showing the active conversation history,
- sending a message on behalf of the selected current agent,
- refreshing the chat after the backend generates the target agent response.

Streamlit should call FastAPI over HTTP. It should not import backend database sessions or call PydanticAI directly.

### PydanticAI

PydanticAI is the agent runtime. The app should create a PydanticAI `Agent` at execution time using the responding agent's stored `description` as the active persona instructions.

For MVP, agents do not have tools. The first PydanticAI integration should support:

- one configured default model,
- plain text output,
- bounded usage limits where supported,
- mocked runner tests.

### SQLite + SQLModel

SQLite keeps local development simple. SQLModel is preferred because it gives a compact model layer that works naturally with FastAPI/Pydantic while still using SQLAlchemy under the hood.

The database should be app-owned. Do not rely on provider-side chat memory.

### Configuration

Use an `app/settings.py` module with environment-backed backend settings:

- `DATABASE_URL`
- `LLM_MODEL`
- provider API key variables such as `OPENAI_API_KEY`
- `DEFAULT_MAX_TURNS`
- `DEFAULT_HISTORY_LIMIT`

Use a frontend environment variable or default constant for:

- `API_BASE_URL`, defaulting to the local FastAPI URL.

Add `.env.example` when implementation begins.

## Proposed Folder Layout

```text
app/
  __init__.py
  main.py
  settings.py
  database.py
  models.py
  schemas.py
  routes/
    __init__.py
    health.py
    users.py
    agents.py
    conversations.py
  services/
    __init__.py
    agent_runner.py
    conversation_service.py
  repositories/
    __init__.py
    agents.py
    conversations.py
    users.py
frontend/
  streamlit_app.py
  api_client.py
tests/
  conftest.py
  test_agents.py
  test_conversations.py
  test_health.py
  test_streamlit_api_client.py
```

The MVP can start with single-file `models.py` and `schemas.py`. Split them into packages later only when they become hard to navigate.

## Domain Model

### User

Stores a minimal owner identity for MVP.

- `id: int`
- `username: str`
- `created_at: datetime`

No password or auth flow is required yet.

### Agent

Stores the user-created persona.

- `id: int`
- `owner_id: int`
- `name: str`
- `description: str`
- `created_at: datetime`
- `updated_at: datetime`

Rules:

- `name` must be unique for MVP.
- `description` is required and should be non-empty.
- Agent persona behavior comes only from `description` in MVP.

### Conversation

Stores a relationship between two agents and execution limits.

- `id: int`
- `agent_one_id: int`
- `agent_two_id: int`
- `status: str`
- `max_turns: int`
- `turn_count: int`
- `last_speaker_agent_id: int | None`
- `created_at: datetime`
- `updated_at: datetime`

Rules:

- `agent_one_id` and `agent_two_id` must be different.
- `turn_count` counts generated agent responses.
- `status` becomes `completed` when `turn_count >= max_turns`.
- `status` becomes `error` when a generation failure is persisted.
- Conversation history is the MVP memory for the selected pair of agents.
- The same agent can have different memory in different conversations with different target agents.
- Agent memory in the MVP means the set of stored conversations connected to that agent, not a global long-term memory profile.

### Message

Stores the durable short-term memory.

- `id: int`
- `conversation_id: int`
- `sender_agent_id: int`
- `recipient_agent_id: int`
- `content: str`
- `sequence_number: int`
- `created_at: datetime`
- `metadata_json: dict | None`

Rules:

- `sequence_number` is monotonic per conversation.
- Messages are returned ordered by `sequence_number`.
- Empty content is invalid.

## API Design

### Health

`GET /health`

Response:

```json
{
  "status": "ok"
}
```

### Users

`POST /users`

Request:

```json
{
  "username": "pramod"
}
```

Response includes `id`, `username`, and `created_at`.

### Agents

`POST /agents`

Request:

```json
{
  "owner_id": 1,
  "name": "Researcher",
  "description": "A careful research agent that asks precise questions."
}
```

`GET /agents`

Returns a flat list of agents for manual selection. This is the MVP replacement for discovery.

Only internally created agents are returned.

`GET /agents/{agent_id}`

Returns one agent or `404`.

### Conversations

`GET /conversations`

Optional query parameters:

- `agent_id`
- `partner_agent_id`
- `status`

This supports the Streamlit UI when the user selects "chat as" and "chat with". If both agent filters are provided, the backend should return conversations that include exactly that pair, regardless of which agent is stored as `agent_one_id`.

`POST /conversations`

Request:

```json
{
  "initiator_agent_id": 1,
  "target_agent_id": 2,
  "max_turns": 5
}
```

Creates an active conversation. The service maps these API fields to the internal `agent_one_id` and `agent_two_id` database fields.

`GET /conversations/{conversation_id}`

Returns metadata, status, and turn count.

`GET /conversations/{conversation_id}/messages`

Returns ordered message history.

`POST /conversations/{conversation_id}/turns`

Request:

```json
{
  "sender_agent_id": 1,
  "recipient_agent_id": 2,
  "content": "What should we build first?"
}
```

Behavior:

1. Store the inbound message from `sender_agent_id`.
2. Generate a response from `recipient_agent_id`.
3. Store the generated response.
4. Increment `turn_count` by 1.
5. Return the generated message and updated conversation status.

If `turn_count >= max_turns`, return a `409 Conflict` and do not call the model.

## Conversation Execution Flow

### Start Conversation

1. API validates the two agent IDs.
2. `ConversationService` loads both agents.
3. Service rejects the request if either ID does not map to a local `Agent` row.
4. Service checks whether an active conversation already exists for the pair.
5. If one exists, the service can return it instead of creating a duplicate.
6. Otherwise, the service creates a `Conversation` with `agent_one_id=initiator_agent_id`, `agent_two_id=target_agent_id`, `status="active"`, `turn_count=0`, and `max_turns`.
7. API returns the conversation.

### Load Conversation For Selected Agents

1. Streamlit sends the selected "chat as" and "chat with" agent IDs to `GET /conversations`.
2. The backend returns existing conversations for that pair, ordered by most recently updated.
3. Streamlit selects the most recent active conversation when one exists.
4. If no conversation exists, Streamlit creates one through `POST /conversations`.
5. Streamlit calls `GET /conversations/{conversation_id}/messages` to display the selected memory.

### Generate Turn

1. API receives `sender_agent_id`, `recipient_agent_id`, and `content`.
2. Service confirms both agents belong to the conversation.
3. Service confirms both agents are local `Agent` records.
4. Service checks conversation status and turn limit.
5. Service stores the inbound message.
6. Service fetches recent messages up to `DEFAULT_HISTORY_LIMIT`.
7. Service formats those messages into short-term context.
8. `AgentRunner` creates a PydanticAI agent for the recipient using the recipient description.
9. `AgentRunner` sends the latest content and context to the model.
10. Service stores the generated response as a message from recipient to sender.
11. Service increments `turn_count`.
12. Service marks the conversation `completed` if the max turn count is reached.

## Short-Term Memory Design

The MVP should store messages in an application-owned `messages` table and rebuild context on each generation.

Memory is scoped to the selected conversation. In the UI, this means:

- selecting Agent A as "chat as" and Agent B as "chat with" loads memory for that pair,
- selecting Agent A as "chat as" and Agent C as "chat with" loads a different memory,
- selecting Agent B as "chat as" and Agent A as "chat with" may use the same underlying conversation, but the UI should make the current speaking direction explicit.

Recommended prompt context shape:

```text
Conversation so far:
[Researcher -> Planner] What should we build first?
[Planner -> Researcher] Start with the database models and agent runner boundary.

Latest message from Researcher:
What tradeoffs should we consider?
```

The responding agent's persona description is passed separately as that PydanticAI agent's active instructions/system-level context. This avoids mixing previous agents' personas into the current agent's identity.

For a later version, the runner can store serialized PydanticAI `ModelMessage` history in `metadata_json` or a dedicated table. That is not required for the first MVP.

## Streamlit Frontend Design

The Streamlit app lives under `frontend/` and communicates with FastAPI through a small API client module.

### Layout

- Sidebar or top panel:
  - user/owner selector or fixed MVP owner ID,
  - agent creation form,
  - list of existing agents.
- Chat controls:
  - "Chat as" selectbox for the current/sender agent,
  - "Chat with" selectbox for the target/recipient agent,
  - status display showing `Agent A -> Agent B`.
- Chat panel:
  - message history for the selected conversation,
  - input field for a new message,
  - send button,
  - visible error state for missing selections, duplicate agent selection, API errors, or completed conversations.

### Streamlit State

Use `st.session_state` only for UI state:

- selected current agent ID,
- selected target agent ID,
- active conversation ID,
- last loaded agents list,
- transient form errors.

Durable state remains in SQLite through the backend API.

### Frontend API Client

`frontend/api_client.py` should wrap the backend endpoints:

- `create_agent(...)`
- `list_agents()`
- `list_conversations(...)`
- `create_conversation(...)`
- `get_messages(...)`
- `generate_turn(...)`

This keeps Streamlit UI code readable and avoids scattering URL construction across the page.

## Agent Runner Boundary

`services/agent_runner.py` should expose a small interface:

```python
class AgentRunner:
    async def generate_reply(
        self,
        *,
        agent_name: str,
        agent_description: str,
        conversation_context: str,
        latest_message: str,
    ) -> str:
        ...
```

The implementation owns PydanticAI-specific details:

- model name,
- instructions/persona construction,
- usage limits,
- provider errors,
- output normalization.

Tests should mock this class rather than making real LLM calls.

## Error Handling

Use clear HTTP errors:

- `400 Bad Request` for invalid input shape or same-agent conversations.
- `404 Not Found` for missing users, agents, or conversations.
- `404 Not Found` for any conversation request that references an agent outside the local database.
- `409 Conflict` for completed conversations or turn limit violations.
- `500 Internal Server Error` only for unexpected failures.

When model generation fails, store the conversation status as `error` with minimal metadata if available.

## Testing Design

Focus tests on deterministic behavior:

- health route returns ok,
- user creation,
- agent creation and unique name validation,
- agent list returns selectable agents,
- conversation creation rejects missing or duplicate agents,
- conversation creation only allows local database agents,
- conversation listing finds an existing memory for a selected agent pair,
- turn generation stores inbound and generated messages,
- turn generation passes bounded context to the runner,
- max turn limit prevents extra model calls,
- Streamlit API client calls the expected backend endpoints,
- LLM runner is mocked in API/service tests.

## Development Notes

- Start with table creation on app startup to keep MVP setup simple.
- Add Alembic when the schema needs real migrations.
- Keep the provider/model configurable, but implement one default provider path first.
- Keep Streamlit local and simple. It is an MVP control surface, not the long-term production frontend.
- Run FastAPI and Streamlit as separate local processes during development.
