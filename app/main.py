from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.database import init_db
from app.exceptions import AppError
from app.observability import configure_observability
from app.routes import agents, conversations, health, users
from app.settings import get_settings


def create_app(*, create_tables_on_startup: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        configure_observability(get_settings())
        if create_tables_on_startup:
            init_db()
        yield

    app = FastAPI(
        title="Internal AI Agent Network",
        version="0.1.0",
        description="MVP API for an internal network of PydanticAI-backed agent personas.",
        lifespan=lifespan,
    )

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    app.include_router(health.router)
    app.include_router(users.router)
    app.include_router(agents.router)
    app.include_router(conversations.router)
    return app


app = create_app()
