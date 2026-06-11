from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database import get_session
from app.exceptions import ConflictError, NotFoundError
from app.repositories import agents as agent_repo
from app.repositories import users as user_repo
from app.schemas import AgentCreate, AgentRead

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("", response_model=AgentRead, status_code=201)
def create_agent(payload: AgentCreate, session: Session = Depends(get_session)):
    owner = user_repo.get_user(session, payload.owner_id)
    if owner is None:
        raise NotFoundError("Owner not found.")

    existing = agent_repo.get_agent_by_name(session, payload.name)
    if existing is not None:
        raise ConflictError("Agent name already exists.")

    return agent_repo.create_agent(
        session,
        owner_id=payload.owner_id,
        name=payload.name,
        description=payload.description,
    )


@router.get("", response_model=list[AgentRead])
def list_agents(session: Session = Depends(get_session)):
    return agent_repo.list_agents(session)


@router.get("/{agent_id}", response_model=AgentRead)
def get_agent(agent_id: int, session: Session = Depends(get_session)):
    agent = agent_repo.get_agent(session, agent_id)
    if agent is None:
        raise NotFoundError("Agent not found.")
    return agent
