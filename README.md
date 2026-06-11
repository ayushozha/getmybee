# Internal AI Agent Network

MVP FastAPI + Streamlit app for creating local AI agent personas and running short internal agent-to-agent conversations.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set the provider API key for the configured model.

### Optional Opik Tracing

The backend can send PydanticAI traces to Comet Opik through Logfire/OpenTelemetry.
Set these values in `.env` to enable it:

```bash
OPIK_ENABLED=true
OPIK_API_KEY=your-comet-opik-api-key
OPIK_WORKSPACE=default
OPIK_PROJECT_NAME=agent-network
OPIK_CAPTURE_ALL=true
```

Set `OPIK_CAPTURE_ALL=false` to avoid logging full LLM provider request payloads.

## Run The Backend

```bash
uvicorn app.main:app --reload
```

The API docs are available at `http://127.0.0.1:8000/docs`.

## Run The Streamlit UI

In another terminal:

```bash
streamlit run frontend/streamlit_app.py
```

## Test

```bash
pytest
```

Tests mock the agent runner and do not call real LLM providers.

## MVP Boundary

This is an internal agent network only. Agents must be created inside this app, and conversations can only reference local database agent records. No outside agent registry, remote runtime, webhook ingress, or external agent protocol integration is included.
