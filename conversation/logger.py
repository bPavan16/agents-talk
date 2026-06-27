import sys
from pathlib import Path

from loguru import logger as _logger

from conversation.models import ConversationState, Message

_LOG_DIR = Path("logs")
_LOG_DIR.mkdir(exist_ok=True)

_logger.remove()
_logger.add(sys.stderr, level="INFO", format="<green>{time:HH:mm:ss}</green> | {message}")
_logger.add(
    _LOG_DIR / "agents-talk.log",
    level="DEBUG",
    rotation="10 MB",
    retention="7 days",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
)


class ConversationLogger:
    def log_message(self, message: Message) -> None:
        _logger.info(
            f"[{message.sender} | Round {message.round_number}] "
            f"model={message.model} tokens={message.total_tokens} latency={message.latency}s"
        )
        _logger.debug(f"[{message.sender}] content: {message.content[:200]}...")

    def log_round_start(self, round_number: int, total_rounds: int) -> None:
        _logger.info(f"━━━ Round {round_number}/{total_rounds} ━━━")

    def log_discussion_start(self, topic: str, agents: list[str], rounds: int) -> None:
        _logger.info(f"Discussion started | topic='{topic}' agents={agents} rounds={rounds}")

    def log_discussion_end(self, state: ConversationState) -> None:
        _logger.info(
            f"Discussion ended | rounds={state.total_rounds} "
            f"total_tokens={state.total_tokens()} total_latency={state.total_latency()}s"
        )

    def log_moderator_start(self) -> None:
        _logger.info("Moderator generating final report...")

    def log_error(self, agent_name: str, error: Exception) -> None:
        _logger.error(f"[{agent_name}] Error: {error}")
