from agents.base import BaseAgent, LLMResponse
from agents.config import AgentConfig
from agents.llm_factory import BaseLLM


class ResearcherAgent(BaseAgent):
    def initialize(self, config: AgentConfig, llm: BaseLLM) -> None:
        self.name = config.name
        self.provider = config.provider
        self.model = config.model
        self.system_prompt = config.system_prompt
        self.temperature = config.temperature
        self.max_tokens = config.max_tokens
        self._llm = llm

    def build_prompt(self, topic: str, history: list[dict]) -> list[dict]:
        if not history:
            content = f"Topic: {topic}\n\nYou are the first to speak. Begin the discussion."
        else:
            lines = "\n".join(
                f"[{m['sender']} - Round {m['round']}]: {m['content']}" for m in history
            )
            content = (
                f"Topic: {topic}\n\n"
                f"=== Discussion so far ===\n{lines}\n\n"
                "Continue the discussion as the Researcher. "
                "Reference specific points made above and add new factual insights."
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
