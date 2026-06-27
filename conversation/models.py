from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Message:
    sender: str
    content: str
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency: float
    round_number: int
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ConversationState:
    topic: str
    total_rounds: int
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: datetime | None = None
    current_round: int = 0
    history: list[Message] = field(default_factory=list)
    running_summary: str = ""
    final_report: str = ""

    def add_message(self, message: Message) -> None:
        self.history.append(message)

    def history_as_dicts(self) -> list[dict]:
        return [
            {
                "sender": m.sender,
                "content": m.content,
                "round": m.round_number,
            }
            for m in self.history
        ]

    def total_tokens(self) -> int:
        return sum(m.total_tokens for m in self.history)

    def total_latency(self) -> float:
        return round(sum(m.latency for m in self.history), 3)
