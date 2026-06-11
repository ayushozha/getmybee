from __future__ import annotations

from dataclasses import dataclass

from app.settings import Settings


@dataclass
class AgentRunner:
    settings: Settings

    async def generate_reply(
        self,
        *,
        agent_name: str,
        agent_description: str,
        conversation_context: str,
        latest_message: str,
    ) -> str:
        try:
            from pydantic_ai import Agent
        except ImportError as exc:
            raise RuntimeError("pydantic-ai is not installed") from exc

        instructions = (
            f"You are {agent_name}.\n\n"
            f"{agent_description}\n\n"
            "Stay in character, answer as this internal agent, and do not claim to be an external service."
        )
        prompt = self._build_prompt(
            conversation_context=conversation_context,
            latest_message=latest_message,
        )
        agent = Agent(self.settings.llm_model, instructions=instructions)
        result = await agent.run(prompt)
        output = getattr(result, "output", None)
        if output is None:
            output = getattr(result, "data", None)
        if output is None:
            output = str(result)
        return str(output).strip()

    def _build_prompt(self, *, conversation_context: str, latest_message: str) -> str:
        parts = []
        if conversation_context:
            parts.append(conversation_context)
        parts.append(f"Latest message:\n{latest_message}")
        return "\n\n".join(parts)


def get_agent_runner(settings: Settings) -> AgentRunner:
    return AgentRunner(settings=settings)
