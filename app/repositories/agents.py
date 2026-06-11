from __future__ import annotations

from sqlmodel import Session, select

from app.models import Agent


def create_agent(session: Session, *, owner_id: int, name: str, description: str) -> Agent:
    agent = Agent(owner_id=owner_id, name=name, description=description)
    session.add(agent)
    session.commit()
    session.refresh(agent)
    return agent


def get_agent(session: Session, agent_id: int) -> Agent | None:
    return session.get(Agent, agent_id)


def get_agent_by_name(session: Session, name: str) -> Agent | None:
    return session.exec(select(Agent).where(Agent.name == name)).first()


def list_agents(session: Session) -> list[Agent]:
    return list(session.exec(select(Agent).order_by(Agent.name)))
