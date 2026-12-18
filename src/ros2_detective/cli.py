"""Entry point for the ros2-detective CLI."""
from __future__ import annotations

import json
import sys
from dataclasses import asdict

import click

from ros2_detective import __version__, diagnoser, report
from ros2_detective.collectors import logs, node_graph, params, qos, tf_tree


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
    context = _collect_context()
    payload = json.dumps(context, indent=2)
    if output:
        with open(output, "w", encoding="utf-8") as fh:
            fh.write(payload)
    else:
        sys.stdout.write(payload + "\n")


def _collect_context() -> dict:
    return {
        "schema_version": 1,
        "tf_tree": _safe_collect_tf(),
        "node_graph": _safe_collect_node_graph(),
        "qos": _safe_collect_qos(),
        "params": _safe_collect_params(),
        "logs": _safe_collect_logs(),
    }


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


def _safe_collect_params() -> dict[str, dict[str, object]]:
    try:
        return params.collect()
    except FileNotFoundError:
        click.echo(
            "warning: `ros2` not found on PATH; "
            "did you source /opt/ros/<distro>/setup.bash?",
            err=True,
        )
        return {}
    except params.ParamsCollectError as exc:
        click.echo(f"warning: params collector failed: {exc}", err=True)
        return {}


@main.command()
@click.option(
    "-f", "--from-file",
    type=click.Path(exists=True, dir_okay=False),
    default=None,
    help="Diagnose a saved snapshot instead of collecting live.",
)
@click.option(
    "-q", "--question",
    default=None,
    help="Describe the symptom in your own words (optional hint for the LLM).",
)
@click.option(
    "--model",
    default=diagnoser.DEFAULT_MODEL,
    show_default=True,
    help="Anthropic model id.",
)
def diagnose(from_file: str | None, question: str | None, model: str) -> None:
    """Collect context, call Claude, and print root cause + fix."""
    if from_file:
        with open(from_file, "r", encoding="utf-8") as fh:
            context = json.load(fh)
    else:
        context = _collect_context()

    try:
        result = diagnoser.diagnose(context, user_question=question, model=model)
    except diagnoser.DiagnoserError as exc:
        click.echo(f"error: {exc}", err=True)
        sys.exit(1)

    report.render(result)


if __name__ == "__main__":
    main()
