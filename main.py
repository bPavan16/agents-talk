import typer

from agents.config import load_config
from client.chat_client import (
    console,
    print_message,
    print_metrics,
    print_moderator_report,
    print_round_header,
    print_welcome,
    prompt_topic,
)
from conversation.manager import ConversationManager
from conversation.models import Message

app = typer.Typer(add_completion=False)


@app.command()
def main(
    topic: str = typer.Argument(None, help="Discussion topic"),
    rounds: int = typer.Option(None, "--rounds", "-r", help="Number of discussion rounds"),
) -> None:
    """Agents Talk — start a multi-agent AI discussion."""
    print_welcome()

    if topic is None:
        topic = prompt_topic()

    config = load_config("config/agents.yaml")
    if rounds is not None:
        config.discussion_rounds = rounds

    console.print(f"\n[bold]Topic:[/bold] {topic}")
    console.print(
        f"[dim]Agents: researcher, writer, debater, philosopher, explorer | "
        f"Rounds: {config.discussion_rounds}[/dim]\n"
    )

    _current_round = {"value": 0}

    def on_round_start(round_num: int, total: int) -> None:
        _current_round["value"] = round_num
        print_round_header(round_num, total)

    def on_message(message: Message) -> None:
        if message.round_number == 0:
            return
        print_message(message)

    manager = ConversationManager(config)
    state = manager.run(topic, on_round_start=on_round_start, on_message=on_message)

    if state.final_report:
        print_moderator_report(state.final_report)

    print_metrics(state)

    conv_id = getattr(state, "_conv_id", None)
    if conv_id:
        console.print(
            f"[dim]Saved → logs/conversation_{conv_id}.json | "
            f"logs/conversation_{conv_id}.md | "
            f"logs/conversations.db[/dim]"
        )


if __name__ == "__main__":
    app()
