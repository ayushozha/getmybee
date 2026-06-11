# Tasks: MVP Implementation

## Phase 1: Project Skeleton

- [ ] Create the source, frontend, and test folders:
  - `app/`
  - `app/routes/`
  - `app/services/`
  - `app/repositories/`
  - `frontend/`
  - `tests/`
- [ ] Add package marker files:
  - `app/__init__.py`
  - `app/routes/__init__.py`
  - `app/services/__init__.py`
  - `app/repositories/__init__.py`
- [ ] Add initial application files:
  - `app/main.py`
  - `app/settings.py`
  - `app/database.py`
  - `app/models.py`
  - `app/schemas.py`
  - `frontend/streamlit_app.py`
  - `frontend/api_client.py`
- [ ] Add dependency files:
  - `requirements.txt`
  - `.env.example`
- [ ] Include dependencies for FastAPI, Uvicorn, SQLModel, PydanticAI, Streamlit, pytest, and HTTP client/test tooling.

## Phase 2: App Foundation

- [ ] Implement environment-backed settings in `app/settings.py`.
- [ ] Configure SQLite connection and session dependency in `app/database.py`.
- [ ] Add frontend configuration for `API_BASE_URL`, defaulting to the local FastAPI URL.
- [ ] Create FastAPI app factory or app instance in `app/main.py`.
- [ ] Register routers from `app/routes/`.
- [ ] Add startup table creation for MVP local development.
- [ ] Add `GET /health`.

## Phase 3: Database Models

- [ ] Implement `User` SQLModel table.
- [ ] Implement `Agent` SQLModel table.
- [ ] Implement `Conversation` SQLModel table.
- [ ] Implement `Message` SQLModel table.
- [ ] Add timestamps and update behavior where needed.
- [ ] Add constraints for unique agent names and valid relationships where practical.

## Phase 4: API Schemas

- [ ] Create request and response schemas for users.
- [ ] Create request and response schemas for agents.
- [ ] Create request and response schemas for conversations.
- [ ] Create request and response schemas for messages.
- [ ] Keep API schemas separate from table models when the shape differs.

## Phase 5: Repository Layer

- [ ] Implement user create/get helpers.
- [ ] Implement agent create/list/get helpers.
- [ ] Implement conversation create/get/update helpers.
- [ ] Implement message create/list helpers.
- [ ] Ensure message history is always returned ordered by `sequence_number`.
- [ ] Keep repository helpers scoped to local database records only; do not add remote agent lookup or external registry behavior.

## Phase 6: Agent Management API

- [ ] Add `POST /users`.
- [ ] Add `POST /agents`.
- [ ] Add `GET /agents`.
- [ ] Add `GET /agents/{agent_id}`.
- [ ] Validate missing owners and duplicate agent names.
- [ ] Add route tests for successful and failed agent creation.

## Phase 7: Conversation API

- [ ] Add `POST /conversations`.
- [ ] Add `GET /conversations` with optional `agent_id`, `partner_agent_id`, and `status` filters.
- [ ] Add `GET /conversations/{conversation_id}`.
- [ ] Add `GET /conversations/{conversation_id}/messages`.
- [ ] Reject conversations between the same agent.
- [ ] Reject missing agent IDs.
- [ ] Reject any conversation request unless both agents are local `Agent` records.
- [ ] Return matching conversations for selected agent pairs regardless of `agent_one_id`/`agent_two_id` ordering.
- [ ] Reuse an existing active conversation for the same selected agent pair when appropriate.
- [ ] Add route tests for conversation creation and lookup.
- [ ] Add tests proving outside/external agent identifiers cannot be used.

## Phase 8: PydanticAI Runner

- [ ] Implement `AgentRunner.generate_reply(...)` in `app/services/agent_runner.py`.
- [ ] Configure the default model through settings.
- [ ] Build the recipient agent with the recipient description as active persona instructions/system-level context.
- [ ] Pass the latest inbound message and formatted conversation context into the run.
- [ ] Return plain text output.
- [ ] Normalize provider errors into application-level exceptions.
- [ ] Add unit tests with a fake or mocked runner; do not call real providers in automated tests.

## Phase 9: Conversation Service

- [ ] Implement `ConversationService` in `app/services/conversation_service.py`.
- [ ] Validate that sender and recipient belong to the conversation.
- [ ] Store the inbound message before generation.
- [ ] Fetch recent message history using `DEFAULT_HISTORY_LIMIT`.
- [ ] Format short-term memory context from recent messages.
- [ ] Generate the recipient response through `AgentRunner`.
- [ ] Store the generated response.
- [ ] Increment `turn_count` only for generated agent responses.
- [ ] Update `last_speaker_agent_id`.
- [ ] Mark the conversation `completed` when `turn_count >= max_turns`.
- [ ] Mark the conversation `error` when generation fails after the inbound message is stored.

## Phase 10: Turn Generation API

- [ ] Add `POST /conversations/{conversation_id}/turns`.
- [ ] Return the generated message and updated conversation metadata.
- [ ] Return `409 Conflict` when the turn limit is reached.
- [ ] Return `409 Conflict` when the conversation is not active.
- [ ] Add API tests proving no model call happens after max turns.
- [ ] Add API tests proving inbound and generated messages are persisted in order.

## Phase 11: Streamlit Frontend

- [ ] Implement `frontend/api_client.py` for backend HTTP calls.
- [ ] Add API client helpers for:
  - creating agents,
  - listing agents,
  - listing conversations for a selected agent pair,
  - creating conversations,
  - fetching messages,
  - generating turns.
- [ ] Implement the Streamlit agent creation form with name and description inputs.
- [ ] Implement the "chat as" agent selector.
- [ ] Implement the "chat with" target agent selector.
- [ ] Prevent selecting the same agent as both sender and target.
- [ ] Populate selectors only from `GET /agents`; do not allow free-form external agent IDs or URLs.
- [ ] Load an existing conversation when the selected agent pair already has memory.
- [ ] Create a new conversation when the selected pair has no existing conversation.
- [ ] Show the active direction, such as `Researcher -> Planner`.
- [ ] Render ordered message history for the selected conversation.
- [ ] Add a chat input for sending a message on behalf of the selected current agent.
- [ ] Call the turn generation API and refresh messages after each response.
- [ ] Show useful UI errors for missing selections, completed conversations, API errors, and backend validation errors.
- [ ] Add lightweight tests for `frontend/api_client.py` with mocked HTTP responses.

## Phase 12: Documentation And Developer Workflow

- [ ] Document setup commands in `README.md` or this spec set.
- [ ] Document required environment variables in `.env.example`.
- [ ] Document manual API testing through FastAPI Swagger UI.
- [ ] Document running FastAPI and Streamlit together.
- [ ] Document that the MVP is an internal agent network only, with no outside agents or protocol integrations.
- [ ] Add notes explaining that production frontend, discovery, and long-term memory are out of scope.

## Phase 13: Verification

- [ ] Run formatting or linting if added.
- [ ] Run the full pytest suite.
- [ ] Manually start the API with Uvicorn.
- [ ] Manually start the Streamlit app.
- [ ] Verify `/health` in the browser or with curl.
- [ ] Verify the API MVP flow manually:
  - create user,
  - create two agents,
  - list agents,
  - create conversation,
  - generate one turn,
  - fetch messages,
  - confirm max turn protection.
- [ ] Verify the Streamlit MVP flow manually:
  - create an agent from the form,
  - select a "chat as" agent,
  - select a different "chat with" agent,
  - send a message,
  - confirm the generated response appears,
  - switch target agents and confirm different memory loads,
  - switch back and confirm the previous conversation history returns.
