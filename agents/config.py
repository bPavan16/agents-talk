from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field


class AgentConfig(BaseModel):
    name: str
    provider: Literal["openrouter", "gemini", "openai"]
    model: str
    system_prompt: str
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = 1024
    fallback_model: str | None = None


class AppConfig(BaseModel):
    agents: dict[str, AgentConfig]
    discussion_rounds: int = 3


def load_config(path: str = "config/agents.yaml") -> AppConfig:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    with config_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    rounds = data.get("discussion_rounds", 3)
    agents = {
        name: AgentConfig(name=name, **cfg)
        for name, cfg in data["agents"].items()
    }
    return AppConfig(agents=agents, discussion_rounds=rounds)
