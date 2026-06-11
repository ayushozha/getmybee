from __future__ import annotations

from sqlalchemy import and_, desc, func, or_
from sqlmodel import Session, select

from app.models import Conversation, ConversationStatus, Message, utc_now


def create_conversation(
    session: Session,
    *,
    agent_one_id: int,
    agent_two_id: int,
    max_turns: int,
) -> Conversation:
    conversation = Conversation(
        agent_one_id=agent_one_id,
        agent_two_id=agent_two_id,
        max_turns=max_turns,
    )
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


def get_conversation(session: Session, conversation_id: int) -> Conversation | None:
    return session.get(Conversation, conversation_id)


def list_conversations(
    session: Session,
    *,
    agent_id: int | None = None,
    partner_agent_id: int | None = None,
    status: str | None = None,
) -> list[Conversation]:
    statement = select(Conversation)

    if agent_id is not None and partner_agent_id is not None:
        statement = statement.where(_pair_filter(agent_id, partner_agent_id))
    elif agent_id is not None:
        statement = statement.where(
            or_(
                Conversation.agent_one_id == agent_id,
                Conversation.agent_two_id == agent_id,
            )
        )

    if status is not None:
        statement = statement.where(Conversation.status == status)

    statement = statement.order_by(desc(Conversation.updated_at), desc(Conversation.id))
    return list(session.exec(statement))


def find_active_conversation_for_pair(
    session: Session,
    *,
    agent_one_id: int,
    agent_two_id: int,
) -> Conversation | None:
    statement = (
        select(Conversation)
        .where(_pair_filter(agent_one_id, agent_two_id))
        .where(Conversation.status == ConversationStatus.active.value)
        .order_by(desc(Conversation.updated_at), desc(Conversation.id))
    )
    return session.exec(statement).first()


def update_conversation(session: Session, conversation: Conversation) -> Conversation:
    conversation.updated_at = utc_now()
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


def create_message(
    session: Session,
    *,
    conversation_id: int,
    sender_agent_id: int,
    recipient_agent_id: int,
    content: str,
    metadata_json: dict | None = None,
) -> Message:
    message = Message(
        conversation_id=conversation_id,
        sender_agent_id=sender_agent_id,
        recipient_agent_id=recipient_agent_id,
        content=content,
        sequence_number=next_sequence_number(session, conversation_id),
        metadata_json=metadata_json,
    )
    session.add(message)
    session.commit()
    session.refresh(message)
    return message


def list_messages(
    session: Session,
    *,
    conversation_id: int,
    limit: int | None = None,
) -> list[Message]:
    if limit is None:
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.sequence_number)
        )
        return list(session.exec(statement))

    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(desc(Message.sequence_number))
        .limit(limit)
    )
    return list(reversed(list(session.exec(statement))))


def next_sequence_number(session: Session, conversation_id: int) -> int:
    statement = select(func.max(Message.sequence_number)).where(
        Message.conversation_id == conversation_id
    )
    current = session.exec(statement).one()
    return int(current or 0) + 1


def _pair_filter(agent_one_id: int, agent_two_id: int):
    return or_(
        and_(
            Conversation.agent_one_id == agent_one_id,
            Conversation.agent_two_id == agent_two_id,
        ),
        and_(
            Conversation.agent_one_id == agent_two_id,
            Conversation.agent_two_id == agent_one_id,
        ),
    )
