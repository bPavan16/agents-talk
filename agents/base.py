from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class LLMResponse:
    content: str
    model: str
    provider: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency: float = 0.0


class BaseAgent(ABC):
    name: str = ""
    provider: str = ""
    model: str = ""
    system_prompt: str = ""
    temperature: float = 0.7
    max_tokens: int = 1024

    @abstractmethod
    def initialize(self, config: dict) -> None:
        pass

    @abstractmethod
    def build_prompt(self, topic: str, history: list[dict]) -> list[dict]:
        pass

    @abstractmethod
    def respond(self, topic: str, history: list[dict]) -> LLMResponse:
        pass
