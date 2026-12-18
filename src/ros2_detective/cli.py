"""Entry point for the ros2-detective CLI."""
from __future__ import annotations

import json
import sys
from dataclasses import asdict

import click

from ros2_detective import __version__
from ros2_detective.collectors import logs, node_graph, qos, tf_tree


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
    context: dict = {
        "schema_version": 1,
        "tf_tree": _safe_collect_tf(),
        "node_graph": _safe_collect_node_graph(),
        "qos": _safe_collect_qos(),
        "params": {},
        "logs": _safe_collect_logs(),
    }
    payload = json.dumps(context, indent=2)
    if output:
        with open(output, "w", encoding="utf-8") as fh:
            fh.write(payload)
    else:
        sys.stdout.write(payload + "\n")


def _safe_collect_tf() -> list[dict]:
    try:
        edges = tf_tree.collect()
    except FileNotFoundError:
        click.echo(
            "warning: `ros2` not found on PATH; "
            "did you source /opt/ros/<distro>/setup.bash?",
            err=True,
        )
        return []
    except tf_tree.TfCollectError as exc:
        click.echo(f"warning: tf_tree collector failed: {exc}", err=True)
        return []
    return [asdict(e) for e in edges]


def _safe_collect_node_graph() -> list[dict]:
    try:
        nodes = node_graph.collect()
    except FileNotFoundError:
        click.echo(
            "warning: `ros2` not found on PATH; "
            "did you source /opt/ros/<distro>/setup.bash?",
            err=True,
        )
        return []
    except node_graph.NodeGraphCollectError as exc:
        click.echo(f"warning: node_graph collector failed: {exc}", err=True)
        return []
    return [asdict(n) for n in nodes]


def _safe_collect_logs() -> list[dict]:
    try:
        entries = logs.collect()
    except OSError as exc:
        click.echo(f"warning: logs collector failed: {exc}", err=True)
        return []
    return [asdict(e) for e in entries]


def _safe_collect_qos() -> list[dict]:
    try:
        endpoints = qos.collect()
    except FileNotFoundError:
        click.echo(
            "warning: `ros2` not found on PATH; "
            "did you source /opt/ros/<distro>/setup.bash?",
            err=True,
        )
        return []
    except qos.QosCollectError as exc:
        click.echo(f"warning: qos collector failed: {exc}", err=True)
        return []
    return [asdict(e) for e in endpoints]


@main.command()
def diagnose() -> None:
    """Collect context, call the LLM, and print root cause + fix."""
    # Wired at M2.
    click.echo("diagnose: not implemented yet (see PLAN.md M2).")
    sys.exit(2)


if __name__ == "__main__":
    main()
