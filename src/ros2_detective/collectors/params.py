"""Collect parameter values per node by shelling out to `ros2 node list` + `ros2 param dump`."""
from __future__ import annotations

import subprocess
import sys

import yaml


class ParamsCollectError(RuntimeError):
    """`ros2 node list` failed in a way we cannot recover from."""


def collect(
    per_node_timeout_sec: int = 10, list_timeout_sec: int = 10
) -> dict[str, dict[str, object]]:
    """Return {node_name: {param_name: value}} for every node currently on the graph.

    Nodes whose dump fails or times out are reported on stderr and skipped.
    """
    try:
        listing = subprocess.run(
            ["ros2", "node", "list"],
            capture_output=True,
            text=True,
            timeout=list_timeout_sec,
        )
    except subprocess.TimeoutExpired as exc:
        raise ParamsCollectError(
            f"`ros2 node list` timed out after {list_timeout_sec}s"
        ) from exc

    if listing.returncode != 0:
        raise ParamsCollectError(
            f"`ros2 node list` exited {listing.returncode}; stderr:\n{listing.stderr.strip()}"
        )

    names = [line.strip() for line in listing.stdout.splitlines() if line.strip()]

    result: dict[str, dict[str, object]] = {}
    for name in names:
        try:
            dump = subprocess.run(
                ["ros2", "param", "dump", name],
                capture_output=True,
                text=True,
                timeout=per_node_timeout_sec,
            )
        except subprocess.TimeoutExpired:
            sys.stderr.write(
                f"warning: `ros2 param dump {name}` timed out after {per_node_timeout_sec}s\n"
            )
            continue
        if dump.returncode != 0:
            sys.stderr.write(
                f"warning: `ros2 param dump {name}` exited {dump.returncode}; "
                f"stderr:\n{dump.stderr.strip()}\n"
            )
            continue
        params = _parse(dump.stdout, node_name=name)
        if params is not None:
            result[name] = params
    return result


def _parse(output: str, node_name: str) -> dict[str, object] | None:
    """Pull the `ros__parameters` subtree out of a `ros2 param dump` block.

    Returns None if the YAML is empty or does not contain the node's parameters.
    """
    try:
        data = yaml.safe_load(output)
    except yaml.YAMLError:
        return None
    if not isinstance(data, dict):
        return None

    # `ros2 param dump` wraps params under the node name key.
    node_block = data.get(node_name)
    if not isinstance(node_block, dict):
        return None

    params = node_block.get("ros__parameters")
    if not isinstance(params, dict):
        return None
    return params
