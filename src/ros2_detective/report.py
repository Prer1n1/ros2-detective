"""Pretty terminal output for a Diagnosis. Wired in Week 3."""
from __future__ import annotations

from rich.console import Console
from rich.panel import Panel

from ros2_detective.diagnoser import Diagnosis


def render(diagnosis: Diagnosis, console: Console | None = None) -> None:
    """Print a Diagnosis as a rich-formatted panel."""
    console = console or Console()
    body = (
        f"[bold]Root cause[/bold]\n{diagnosis.root_cause}\n\n"
        f"[bold]Why[/bold]\n{diagnosis.why}\n\n"
        f"[bold]Fix[/bold]\n{diagnosis.fix_command}\n\n"
        f"[dim]confidence: {diagnosis.confidence:.0%}[/dim]"
    )
    console.print(Panel(body, title="ros2-detective", border_style="cyan"))
