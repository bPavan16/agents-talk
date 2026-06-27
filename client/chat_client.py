from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.rule import Rule
from rich.table import Table
from rich import box

from conversation.models import ConversationState, Message

console = Console()

_AGENT_COLORS = {
    "researcher": "cyan",
    "writer": "green",
    "debater": "red",
    "philosopher": "magenta",
    "explorer": "yellow",
    "moderator": "blue",
}


def print_welcome() -> None:
    console.print(
        Panel.fit(
            "[bold white]Agents Talk[/bold white]\n"
            "[dim]Multi-Agent AI Discussion System[/dim]",
            border_style="bright_blue",
            padding=(1, 4),
        )
    )
    console.print()


def prompt_topic() -> str:
    console.print("[bold]Enter a discussion topic:[/bold]")
    topic = console.input("[bright_blue]> [/bright_blue]").strip()
    if not topic:
        raise ValueError("Topic cannot be empty.")
    return topic


def print_round_header(round_num: int, total_rounds: int) -> None:
    console.print()
    console.rule(f"[bold]Round {round_num} / {total_rounds}[/bold]", style="bright_blue")
    console.print()


def print_message(message: Message) -> None:
    color = _AGENT_COLORS.get(message.sender, "white")
    meta = (
        f"[dim]model: {message.model} | "
        f"tokens: {message.total_tokens} | "
        f"latency: {message.latency}s[/dim]"
    )
    panel = Panel(
        Markdown(message.content),
        title=f"[bold {color}]{message.sender.upper()}[/bold {color}]",
        subtitle=meta,
        border_style=color,
        padding=(0, 1),
    )
    console.print(panel)
    console.print()


def print_moderator_report(report: str) -> None:
    console.print()
    console.rule("[bold blue]FINAL REPORT - MODERATOR[/bold blue]", style="blue")
    console.print()
    console.print(Panel(Markdown(report), border_style="blue", padding=(1, 2)))
    console.print()


def print_metrics(state: ConversationState) -> None:
    console.print()
    console.rule("[bold]Discussion Metrics[/bold]", style="dim")
    table = Table(box=box.SIMPLE, show_header=True, header_style="bold dim")
    table.add_column("Agent", style="bold")
    table.add_column("Rounds", justify="right")
    table.add_column("Total Tokens", justify="right")
    table.add_column("Total Latency", justify="right")

    by_agent: dict[str, dict] = {}
    for m in state.history:
        if m.round_number == 0:
            continue
        if m.sender not in by_agent:
            by_agent[m.sender] = {"rounds": 0, "tokens": 0, "latency": 0.0}
        by_agent[m.sender]["rounds"] += 1
        by_agent[m.sender]["tokens"] += m.total_tokens
        by_agent[m.sender]["latency"] += m.latency

    for agent, stats in by_agent.items():
        color = _AGENT_COLORS.get(agent, "white")
        table.add_row(
            f"[{color}]{agent}[/{color}]",
            str(stats["rounds"]),
            str(stats["tokens"]),
            f"{stats['latency']:.2f}s",
        )

    console.print(table)
    console.print(
        f"[dim]Total tokens: {state.total_tokens()} | "
        f"Total latency: {state.total_latency()}s[/dim]"
    )
    console.print()


def make_spinner(label: str) -> Progress:
    return Progress(
        SpinnerColumn(),
        TextColumn(f"[bold cyan]{label}[/bold cyan]"),
        transient=True,
        console=console,
    )
