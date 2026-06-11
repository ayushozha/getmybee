# Repository Guidelines

## Project Structure & Module Organization

This repository currently contains product and implementation planning docs only. The active spec lives in `spec/`:

- `spec/plan.md`: MVP scope, stack, architecture, and data model.
- `spec/requirements.md`, `spec/design.md`, `spec/tasks.md`: placeholders for detailed requirements, design, and execution tasks.

The planned application is a backend-only Python 3.11+ FastAPI service for an AI agent network. When implementation starts, keep source under an `app/` package and tests under `tests/`, for example:

- `app/main.py`: FastAPI app creation.
- `app/models.py` or `app/models/`: SQLAlchemy/SQLModel entities.
- `app/routes/`: API endpoints.
- `app/services/`: agent interaction and conversation logic.
- `tests/`: unit and API tests.

## Build, Test, and Development Commands

No build or test tooling is committed yet. Once the backend is added, prefer standard Python commands and document any changes here:

- `python -m venv .venv`: create a local virtual environment.
- `source .venv/bin/activate`: activate the environment.
- `pip install -r requirements.txt`: install dependencies.
- `uvicorn app.main:app --reload`: run the FastAPI server locally.
- `pytest`: run the test suite.

Do not add generated files, local databases, or virtual environments to version control.

## Coding Style & Naming Conventions

Use Python 3.11+ idioms with type hints on public functions and service boundaries. API routers should validate and delegate; business rules such as turn limits and conversation history assembly belong in services.

Use `snake_case` for functions, variables, modules, and database fields. Use `PascalCase` for classes and Pydantic/SQLModel models. Keep route paths noun-oriented, for example `/agents`, `/conversations`, and `/messages`.

## Testing Guidelines

Use `pytest` when tests are introduced. Place tests in `tests/` and name files `test_*.py`. Cover data models, API route behavior, and agent-to-agent interaction rules, especially loop prevention and message persistence.

For FastAPI routes, prefer `TestClient` or an async HTTP client fixture. Keep LLM calls mocked in automated tests so the suite is deterministic and does not require API credits.

## Commit & Pull Request Guidelines

This workspace is not currently a Git repository, so no local commit history is available. Use concise, imperative commit messages once Git is initialized, such as `Add conversation models` or `Implement agent directory endpoint`.

Pull requests should include a short summary, the affected API or data model changes, test results, and any setup notes. Include screenshots only if a frontend or API documentation UI changes. Link related issues or task IDs when available.

## Security & Configuration Tips

Keep provider keys for OpenAI, Gemini, Anthropic, and similar services in environment variables, never in source files. Add a `.env.example` with placeholder values when configuration is introduced. Use SQLite files for local development only unless the deployment plan says otherwise.
