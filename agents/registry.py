from agents.config import AgentConfig, AppConfig
from agents.llm_factory import LLMFactory

from agents.researcher.agent import ResearcherAgent
from agents.writer.agent import WriterAgent
from agents.debater.agent import DebaterAgent
from agents.philosopher.agent import PhilosopherAgent
from agents.explorer.agent import ExplorerAgent
from agents.moderator.agent import ModeratorAgent
from agents.base import BaseAgent

_AGENT_CLASSES: dict[str, type[BaseAgent]] = {
    "researcher": ResearcherAgent,
    "writer": WriterAgent,
    "debater": DebaterAgent,
    "philosopher": PhilosopherAgent,
    "explorer": ExplorerAgent,
    "moderator": ModeratorAgent,
}

DISCUSSION_ORDER = ["researcher", "writer", "debater", "philosopher", "explorer"]


class AgentRegistry:
    def __init__(self, config: AppConfig):
        self._agents: dict[str, BaseAgent] = {}
        self._load(config)

    def _load(self, config: AppConfig) -> None:
        for name, agent_cfg in config.agents.items():
            cls = _AGENT_CLASSES.get(name)
            if cls is None:
                raise ValueError(f"No agent class registered for: {name}")
            llm = LLMFactory.create(agent_cfg.provider)
            agent = cls()
            agent.initialize(agent_cfg, llm)
            self._agents[name] = agent

    def get(self, name: str) -> BaseAgent:
        if name not in self._agents:
            raise KeyError(f"Agent not found: {name}")
        return self._agents[name]

    def discussion_agents(self) -> list[BaseAgent]:
        return [self._agents[n] for n in DISCUSSION_ORDER if n in self._agents]

    def moderator(self) -> ModeratorAgent:
        return self._agents["moderator"]  # type: ignore[return-value]
