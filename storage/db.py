import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from conversation.models import ConversationState
from storage.models import Base, ConversationRecord, MessageRecord

_DB_PATH = Path("logs/conversations.db")
_DB_PATH.parent.mkdir(exist_ok=True)

_engine = create_engine(f"sqlite:///{_DB_PATH}", echo=False)
Base.metadata.create_all(_engine)


class Storage:
    def save(self, state: ConversationState) -> int:
        with Session(_engine) as session:
            record = ConversationRecord(
                topic=state.topic,
                start_time=state.start_time,
                end_time=state.end_time or datetime.utcnow(),
                total_rounds=state.total_rounds,
            )
            session.add(record)
            session.flush()

            for msg in state.history:
                session.add(
                    MessageRecord(
                        conversation_id=record.id,
                        sender=msg.sender,
                        content=msg.content,
                        provider=msg.provider,
                        model=msg.model,
                        prompt_tokens=msg.prompt_tokens,
                        completion_tokens=msg.completion_tokens,
                        total_tokens=msg.total_tokens,
                        latency=msg.latency,
                        round_number=msg.round_number,
                        timestamp=msg.timestamp,
                    )
                )

            session.commit()
            conv_id = record.id

        self._export_json(state, conv_id)
        self._export_markdown(state, conv_id)
        return conv_id

    def _export_json(self, state: ConversationState, conv_id: int) -> None:
        out = Path(f"logs/conversation_{conv_id}.json")
        data = {
            "id": conv_id,
            "topic": state.topic,
            "start_time": state.start_time.isoformat(),
            "end_time": state.end_time.isoformat() if state.end_time else None,
            "total_rounds": state.total_rounds,
            "total_tokens": state.total_tokens(),
            "total_latency": state.total_latency(),
            "messages": [
                {
                    "sender": m.sender,
                    "round": m.round_number,
                    "content": m.content,
                    "provider": m.provider,
                    "model": m.model,
                    "prompt_tokens": m.prompt_tokens,
                    "completion_tokens": m.completion_tokens,
                    "total_tokens": m.total_tokens,
                    "latency": m.latency,
                    "timestamp": m.timestamp.isoformat(),
                }
                for m in state.history
            ],
            "final_report": state.final_report,
        }
        out.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _export_markdown(self, state: ConversationState, conv_id: int) -> None:
        out = Path(f"logs/conversation_{conv_id}.md")
        lines = [
            f"# Agents Talk — Conversation #{conv_id}",
            f"\n**Topic:** {state.topic}",
            f"**Date:** {state.start_time.strftime('%Y-%m-%d %H:%M:%S UTC')}",
            f"**Rounds:** {state.total_rounds}",
            f"**Total Tokens:** {state.total_tokens()}",
            f"**Total Latency:** {state.total_latency()}s",
            "\n---\n",
        ]

        discussion_msgs = [m for m in state.history if m.round_number > 0]
        current_round = 0
        for msg in discussion_msgs:
            if msg.round_number != current_round:
                current_round = msg.round_number
                lines.append(f"\n## Round {current_round}\n")
            lines.append(f"### {msg.sender.capitalize()}")
            lines.append(f"*Model: {msg.model} | Tokens: {msg.total_tokens} | Latency: {msg.latency}s*\n")
            lines.append(msg.content)
            lines.append("")

        if state.final_report:
            lines.append("\n---\n")
            lines.append("# Final Report — Moderator\n")
            lines.append(state.final_report)

        out.write_text("\n".join(lines), encoding="utf-8")
