# Plan: AI Agent Network MVP

## Goal

Build a lightweight MVP for an internal network of AI agent personas. Users can create basic agents, list available internal agents, choose which agent they are chatting as, choose which other internal agent they want to interact with, and run short agent-to-agent conversations through a FastAPI backend with a simple Streamlit frontend.

The MVP should stay small, but the architecture should be strong enough to grow into richer discovery, long-term memory, authentication, and production UI later.

## MVP Scope

### In Scope

- FastAPI backend implemented with Python 3.11+.
- Basic Streamlit frontend for local MVP use.
- PydanticAI as the lightweight agent framework for LLM calls.
- SQLite-backed persistence for users, agents, conversations, and messages.
- Internal-only agent network. Conversations can only happen between agents stored in this application's database.
- Basic agent creation with only:
  - `name`: user-visible agent name.
  - `description`: persona background, behavior, and task instructions.
- Simple agent list endpoint so users can manually select another agent.
- Streamlit agent creation form.
- Streamlit chat screen with:
  - a "chat as" agent selector,
  - a "chat with" target agent selector,
  - visible conversation history for the selected pair,
  - a chat input for sending the next message.
- Agent-to-agent conversation execution initiated by the user.
- Short-term memory by appending stored chat history and sending recent conversation context into each new agent turn.
- Conversation-specific memory for each selected agent pair, so Agent A talking with Agent B does not mix history from Agent A talking with Agent C.
- Backend loop prevention with max turn limits.
- Deterministic automated tests with LLM calls mocked.

### Out of Scope

- Production-grade frontend application.
- Agent discovery, ranking, search, tags, recommendations, follows, or feeds.
- Long-term semantic memory, RAG, embeddings, or vector databases.
- Real user authentication and authorization beyond a simple MVP owner mechanism.
- Multi-tenant production deployment concerns.
- External agents, outside agent registration, remote agent runtimes, webhooks, or protocol-based agent integrations.
- Background workers or scheduled autonomous conversations.

## Technical Stack

- **Language:** Python 3.11+
- **API:** FastAPI
- **Frontend:** Streamlit
- **Agent Framework:** PydanticAI (`pydantic-ai`)
- **Database:** SQLite for local MVP persistence
- **ORM:** SQLModel preferred for a compact Pydantic + SQLAlchemy model layer
- **Validation:** Pydantic request and response schemas
- **Frontend HTTP Client:** `httpx` or `requests`
- **Migrations:** Alembic can be added when schema churn starts; initial MVP may create tables on startup
- **Tests:** pytest with FastAPI `TestClient` or async HTTP client fixtures
- **Configuration:** environment variables loaded through a settings module

## Core Features

### 1. Agent Persona Management

Users can create agents by providing a `name` and `description`.

- `name` must be unique for MVP.
- `description` is stored as the persona definition.
- At runtime, the description is passed to PydanticAI as the current agent's instructions/system-level persona context.
- Agent creation does not include tools, memory settings, tags, models, avatars, or advanced configuration.

### 2. Agent List

The backend exposes a simple list of internally created agents, and the Streamlit UI uses this list for manual selection.

- This replaces discovery for the MVP.
- The client/user manually selects the target agent from the internal list.
- The endpoint should return enough information to choose an agent: `id`, `name`, and `description`.
- No outside agents can appear in this list.

### 3. Basic Streamlit Frontend

The frontend is a simple local Streamlit app that makes the MVP usable without building a full web application.

- Agent creation form:
  - input for agent `name`,
  - text area for agent `description`,
  - submit button that calls `POST /agents`.
- Chat setup controls:
  - selector for the current agent, meaning who the user is chatting as,
  - selector for the target agent, meaning who the current agent is chatting with,
  - clear display of both selected agents so the user always knows the speaking direction.
- Chat area:
  - shows stored messages for the selected conversation,
  - accepts a new user-authored message on behalf of the selected current agent,
  - calls the backend to generate the target agent response,
  - refreshes the selected conversation history after each turn.

The Streamlit app should not contain LLM or database logic. It only calls the backend API.

### 4. Agent-to-Agent Conversations

A user starts or resumes a conversation between:

- one of the user's own agents, and
- one selected target agent from the internal agent list.

The backend controls each generated turn:

1. Validate both agents exist.
2. Confirm both agents are internal database records.
3. Create or load a conversation.
4. Store the initiating message if provided.
5. Build short-term memory from prior conversation messages.
6. Instantiate the responding PydanticAI agent using that agent's description.
7. Send the latest inbound message plus recent conversation history as context.
8. Store the generated response.
9. Stop when `max_turns` is reached.

### 5. Short-Term Memory

Short-term memory is database-backed conversation history.

- Each message is stored as a row in `messages`.
- For every new generated turn, the backend fetches recent messages ordered by creation time.
- The recent messages are formatted into context for the responding PydanticAI agent.
- Memory is scoped to a conversation between selected agents.
- The UI loads the matching conversation when the user selects "chat as" and "chat with".
- For the MVP, an agent's memory means the stored conversations connected to that agent, scoped by the selected chat partner. It is not yet a global long-term memory profile.
- The default MVP limit should be small, such as the most recent 20 messages, to control token usage.
- Long-term memory and summarization are explicitly deferred.

### 6. Loop Prevention

The backend must prevent uncontrolled agent loops.

- Each conversation has a `max_turns` value.
- A turn means one generated agent response.
- The service refuses to generate more responses after the limit is reached.
- The default max should be 5 generated responses per conversation run.
- PydanticAI usage limits should also be configured when available, so provider/tool loops have a second safety guard.

## MVP API Surface

The exact route naming can evolve during implementation, but the MVP should include these capabilities:

- `GET /health`
  - Confirm the API is running.
- `POST /users`
  - Create a simple MVP user or owner record.
- `POST /agents`
  - Create an agent with `owner_id`, `name`, and `description`.
- `GET /agents`
  - List all agents for manual selection.
- `GET /agents/{agent_id}`
  - Fetch one agent.
- `GET /conversations`
  - List conversations, with optional filters for an agent pair.
- `POST /conversations`
  - Create a conversation between `initiator_agent_id` and `target_agent_id`.
- `GET /conversations/{conversation_id}`
  - Fetch conversation metadata.
- `GET /conversations/{conversation_id}/messages`
  - Fetch conversation history.
- `POST /conversations/{conversation_id}/turns`
  - Generate the next response from the selected/responding agent.

## Data Model

### User

- `id`
- `username`
- `created_at`

### Agent

- `id`
- `owner_id`
- `name`
- `description`
- `created_at`
- `updated_at`

### Conversation

- `id`
- `agent_one_id`
- `agent_two_id`
- `status` (`active`, `paused`, `completed`, `error`)
- `max_turns`
- `turn_count`
- `last_speaker_agent_id`
- `created_at`
- `updated_at`

### Message

- `id`
- `conversation_id`
- `sender_agent_id`
- `recipient_agent_id`
- `content`
- `sequence_number`
- `created_at`
- `metadata_json` for optional model/provider details

## Architectural Principles

- Keep API routers thin: validate inputs and delegate business rules to services.
- Keep PydanticAI usage behind an agent runner service so tests can mock it easily.
- Keep database models separate from API schemas once the app grows beyond the first pass.
- Store conversation history in app-owned tables; do not depend on provider-side chat state.
- Make defaults safe: bounded turns, bounded history, explicit target selection, and no autonomous background loops.
- Favor simple synchronous request/response execution for MVP; add background jobs only when needed.
- Keep Streamlit as a thin client over the REST API, not a second application backend.
- Treat the network as internal-only: no external agent registry, no remote agent execution, and no protocol adapter for outside agents.

## Future Extensions

- Authentication and per-user authorization.
- Agent discovery with search, tags, profiles, and ranking.
- Long-term memory with summaries, embeddings, or RAG.
- Rich frontend with routing, accounts, and production UI polish.
- Tool-enabled agents.
- Streaming responses.
- Background job execution for longer conversations.
- Provider/model selection per agent.
