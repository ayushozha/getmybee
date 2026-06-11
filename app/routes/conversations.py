from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.database import get_session
from app.exceptions import NotFoundError
from app.repositories import conversations as conversation_repo
from app.schemas import ConversationCreate, ConversationRead, MessageRead, TurnCreate, TurnRead
from app.services.agent_runner import AgentRunner, get_agent_runner
from app.services.conversation_service import ConversationService
from app.settings import Settings, get_settings

router = APIRouter(prefix="/conversations", tags=["conversations"])


def get_conversation_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> ConversationService:
    runner: AgentRunner = get_agent_runner(settings)
    return ConversationService(session=session, settings=settings, runner=runner)


@router.get("", response_model=list[ConversationRead])
def list_conversations(
    agent_id: int | None = Query(default=None),
    partner_agent_id: int | None = Query(default=None),
    status: str | None = Query(default=None),
    session: Session = Depends(get_session),
):
    return conversation_repo.list_conversations(
        session,
        agent_id=agent_id,
        partner_agent_id=partner_agent_id,
        status=status,
    )


@router.post("", response_model=ConversationRead, status_code=201)
def create_conversation(
    payload: ConversationCreate,
    service: ConversationService = Depends(get_conversation_service),
):
    return service.create_conversation(
        initiator_agent_id=payload.initiator_agent_id,
        target_agent_id=payload.target_agent_id,
        max_turns=payload.max_turns,
    )


@router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(conversation_id: int, session: Session = Depends(get_session)):
    conversation = conversation_repo.get_conversation(session, conversation_id)
    if conversation is None:
        raise NotFoundError("Conversation not found.")
    return conversation


@router.get("/{conversation_id}/messages", response_model=list[MessageRead])
def get_messages(conversation_id: int, session: Session = Depends(get_session)):
    conversation = conversation_repo.get_conversation(session, conversation_id)
    if conversation is None:
        raise NotFoundError("Conversation not found.")
    return conversation_repo.list_messages(session, conversation_id=conversation_id)


@router.post("/{conversation_id}/turns", response_model=TurnRead)
async def generate_turn(
    conversation_id: int,
    payload: TurnCreate,
    service: ConversationService = Depends(get_conversation_service),
):
    message, conversation = await service.generate_turn(
        conversation_id=conversation_id,
        sender_agent_id=payload.sender_agent_id,
        recipient_agent_id=payload.recipient_agent_id,
        content=payload.content,
    )
    return TurnRead(message=message, conversation=conversation)
