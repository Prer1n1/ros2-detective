"""Entry point for the ros2-detective CLI."""
from __future__ import annotations

import json
import sys

import click

from ros2_detective import __version__


@click.group()
@click.version_option(__version__, prog_name="ros2-detective")
def main() -> None:
    """Plain-English diagnosis for broken ROS2 robots."""


@main.command()
@click.option(
    "--output", "-o",
    type=click.Path(dir_okay=False, writable=True),
    default=None,
    help="Write collected context as JSON to this path instead of stdout.",
)
def collect(output: str | None) -> None:
    """Collect ROS2 runtime context (TF tree, nodes, QoS, params, logs) as JSON."""
    # Day 6 of Week 1 wires the real collectors in here.
    context: dict = {
        "schema_version": 1,
        "tf_tree": [],
        "node_graph": [],
        "qos": {},
        "params": {},
        "logs": [],
    }
    payload = json.dumps(context, indent=2)
    if output:
        with open(output, "w", encoding="utf-8") as fh:
            fh.write(payload)
    else:
        sys.stdout.write(payload + "\n")


@main.command()
def diagnose() -> None:
    """Collect context, call the LLM, and print root cause + fix."""
    # Wired in Week 3.
    click.echo("diagnose: not implemented yet (see PLAN.md Week 2-3).")
    sys.exit(2)


if __name__ == "__main__":
    main()
