from agents.base import BaseAgent, LLMResponse
from agents.config import AgentConfig
from agents.llm_factory import BaseLLM

_MODERATOR_SYSTEM = """You are the Moderator of a multi-agent AI discussion.

Your job is to synthesize the entire conversation into a structured final report.

Always produce this exact structure:

## Executive Summary
[2-3 sentence overview of the discussion]

## Key Agreements
[Bullet points of what agents agreed on]

## Key Disagreements
[Bullet points of the main conflicts and debates]

## Strongest Arguments
[The most compelling points made during the discussion]

## Open Questions
[Unresolved questions or areas needing further exploration]

## Final Conclusion
[Your definitive synthesis and recommendation based on the discussion]

Be objective, balanced, and thorough."""


class ModeratorAgent(BaseAgent):
    def initialize(self, config: AgentConfig, llm: BaseLLM) -> None:
        self.name = config.name
        self.provider = config.provider
        self.model = config.model
        self.system_prompt = config.system_prompt or _MODERATOR_SYSTEM
        self.temperature = config.temperature
        self.max_tokens = config.max_tokens
        self._llm = llm

    def build_prompt(self, topic: str, history: list[dict]) -> list[dict]:
        lines = "\n\n".join(
            f"[{m['sender']} - Round {m['round']}]:\n{m['content']}" for m in history
        )
        content = (
            f"Topic: {topic}\n\n"
            f"=== Full Discussion Transcript ===\n\n{lines}\n\n"
            "Now produce the final synthesis report following your instructions exactly."
        )
        return [{"role": "user", "content": content}]

    def respond(self, topic: str, history: list[dict]) -> LLMResponse:
        messages = self.build_prompt(topic, history)
        return self._llm.generate(
            model=self.model,
            system_prompt=self.system_prompt,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )

    def synthesize(self, topic: str, history: list[dict]) -> LLMResponse:
        return self.respond(topic, history)
