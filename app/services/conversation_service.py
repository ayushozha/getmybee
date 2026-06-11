from __future__ import annotations

from dataclasses import dataclass

from sqlmodel import Session

from app.exceptions import AgentGenerationError, BadRequestError, ConflictError, NotFoundError
from app.models import Agent, Conversation, ConversationStatus, Message
from app.repositories import agents as agent_repo
from app.repositories import conversations as conversation_repo
from app.services.agent_runner import AgentRunner
from app.settings import Settings


@dataclass
class ConversationService:
    session: Session
    settings: Settings
    runner: AgentRunner

    def create_conversation(
        self,
        *,
        initiator_agent_id: int,
        target_agent_id: int,
        max_turns: int | None = None,
    ) -> Conversation:
        if initiator_agent_id == target_agent_id:
            raise BadRequestError("A conversation requires two different agents.")

        initiator = self._get_local_agent(initiator_agent_id)
        target = self._get_local_agent(target_agent_id)

        existing = conversation_repo.find_active_conversation_for_pair(
            self.session,
            agent_one_id=initiator.id,
            agent_two_id=target.id,
        )
        if existing is not None:
            return existing

        return conversation_repo.create_conversation(
            self.session,
            agent_one_id=initiator.id,
            agent_two_id=target.id,
            max_turns=max_turns or self.settings.default_max_turns,
        )

    async def generate_turn(
        self,
        *,
        conversation_id: int,
        sender_agent_id: int,
        recipient_agent_id: int,
        content: str,
    ) -> tuple[Message, Conversation]:
        conversation = conversation_repo.get_conversation(self.session, conversation_id)
        if conversation is None:
            raise NotFoundError("Conversation not found.")

        if sender_agent_id == recipient_agent_id:
            raise BadRequestError("Sender and recipient must be different agents.")

        if conversation.status != ConversationStatus.active.value:
            raise ConflictError("Conversation is not active.")

        if conversation.turn_count >= conversation.max_turns:
            conversation.status = ConversationStatus.completed.value
            conversation_repo.update_conversation(self.session, conversation)
            raise ConflictError("Conversation turn limit has been reached.")

        sender = self._get_local_agent(sender_agent_id)
        recipient = self._get_local_agent(recipient_agent_id)
        self._validate_conversation_agent(conversation, sender.id)
        self._validate_conversation_agent(conversation, recipient.id)

        inbound = conversation_repo.create_message(
            self.session,
            conversation_id=conversation.id,
            sender_agent_id=sender.id,
            recipient_agent_id=recipient.id,
            content=content,
        )

        recent_messages = conversation_repo.list_messages(
            self.session,
            conversation_id=conversation.id,
            limit=self.settings.default_history_limit,
        )
        context = self._format_context(
            conversation=conversation,
            messages=[message for message in recent_messages if message.id != inbound.id],
        )

        try:
            response_text = await self.runner.generate_reply(
                agent_name=recipient.name,
                agent_description=recipient.description,
                conversation_context=context,
                latest_message=content,
            )
        except Exception as exc:  # noqa: BLE001
            conversation.status = ConversationStatus.error.value
            conversation_repo.update_conversation(self.session, conversation)
            raise AgentGenerationError(f"Agent generation failed: {exc}") from exc

        if not response_text:
            conversation.status = ConversationStatus.error.value
            conversation_repo.update_conversation(self.session, conversation)
            raise AgentGenerationError("Agent generation returned an empty response.")

        generated = conversation_repo.create_message(
            self.session,
            conversation_id=conversation.id,
            sender_agent_id=recipient.id,
            recipient_agent_id=sender.id,
            content=response_text,
            metadata_json={"model": self.settings.llm_model},
        )

        conversation.turn_count += 1
        conversation.last_speaker_agent_id = recipient.id
        if conversation.turn_count >= conversation.max_turns:
            conversation.status = ConversationStatus.completed.value
        conversation = conversation_repo.update_conversation(self.session, conversation)
        return generated, conversation

    def _get_local_agent(self, agent_id: int) -> Agent:
        agent = agent_repo.get_agent(self.session, agent_id)
        if agent is None:
            raise NotFoundError("Agent not found in the internal network.")
        if agent.id is None:
            raise NotFoundError("Agent not found in the internal network.")
        return agent

    def _validate_conversation_agent(self, conversation: Conversation, agent_id: int) -> None:
        if agent_id not in {conversation.agent_one_id, conversation.agent_two_id}:
            raise BadRequestError("Agent does not belong to this conversation.")

    def _format_context(self, *, conversation: Conversation, messages: list[Message]) -> str:
        if not messages:
            return ""

        agent_ids = {conversation.agent_one_id, conversation.agent_two_id}
        name_by_id = {
            agent_id: self._get_local_agent(agent_id).name
            for agent_id in agent_ids
        }
        lines = ["Conversation so far:"]
        for message in messages:
            sender = name_by_id.get(message.sender_agent_id, f"Agent {message.sender_agent_id}")
            recipient = name_by_id.get(
                message.recipient_agent_id,
                f"Agent {message.recipient_agent_id}",
            )
            lines.append(f"[{sender} -> {recipient}] {message.content}")
        return "\n".join(lines)
