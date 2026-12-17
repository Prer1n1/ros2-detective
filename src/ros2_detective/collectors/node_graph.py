"""Collect the ROS2 node graph by shelling out to `ros2 node list` + `ros2 node info`."""
from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass, field


@dataclass
class NodePort:
    name: str
    type: str


@dataclass
class NodeInfo:
    name: str
    publishers: list[NodePort] = field(default_factory=list)
    subscribers: list[NodePort] = field(default_factory=list)
    service_servers: list[NodePort] = field(default_factory=list)
    service_clients: list[NodePort] = field(default_factory=list)
    action_servers: list[NodePort] = field(default_factory=list)
    action_clients: list[NodePort] = field(default_factory=list)


class NodeGraphCollectError(RuntimeError):
    """`ros2 node list` failed in a way we cannot recover from."""


_SECTION_FIELDS = {
    "Subscribers:": "subscribers",
    "Publishers:": "publishers",
    "Service Servers:": "service_servers",
    "Service Clients:": "service_clients",
    "Action Servers:": "action_servers",
    "Action Clients:": "action_clients",
}


def collect(per_node_timeout_sec: int = 10, list_timeout_sec: int = 10) -> list[NodeInfo]:
    """Return one NodeInfo per node currently on the ROS graph.

    Nodes that fail or time out are reported on stderr and skipped, rather than
    silently dropped — losing data without a trace led us astray once already.
    """
    try:
        listing = subprocess.run(
            ["ros2", "node", "list"],
            capture_output=True,
            text=True,
            timeout=list_timeout_sec,
        )
    except subprocess.TimeoutExpired as exc:
        raise NodeGraphCollectError(
            f"`ros2 node list` timed out after {list_timeout_sec}s"
        ) from exc

    if listing.returncode != 0:
        raise NodeGraphCollectError(
            f"`ros2 node list` exited {listing.returncode}; stderr:\n{listing.stderr.strip()}"
        )

    names = [line.strip() for line in listing.stdout.splitlines() if line.strip()]

    nodes: list[NodeInfo] = []
    for name in names:
        try:
            info = subprocess.run(
                ["ros2", "node", "info", name],
                capture_output=True,
                text=True,
                timeout=per_node_timeout_sec,
            )
        except subprocess.TimeoutExpired:
            sys.stderr.write(
                f"warning: `ros2 node info {name}` timed out after {per_node_timeout_sec}s\n"
            )
            continue
        if info.returncode != 0:
            sys.stderr.write(
                f"warning: `ros2 node info {name}` exited {info.returncode}; "
                f"stderr:\n{info.stderr.strip()}\n"
            )
            continue
        nodes.append(_parse(info.stdout))
    return nodes


def _parse(output: str) -> NodeInfo:
    """Parse one `ros2 node info /foo` block into a NodeInfo.

    Expected shape (whitespace-sensitive):
        /foo
          Subscribers:
            /topic1: std_msgs/msg/String
          Publishers:
            /topic2: std_msgs/msg/Int32
          ...
    """
    lines = output.splitlines()
    name = ""
    for line in lines:
        if line.strip():
            name = line.strip()
            break

    node = NodeInfo(name=name)
    current_field: str | None = None

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped == name:
            continue
        if stripped in _SECTION_FIELDS:
            current_field = _SECTION_FIELDS[stripped]
            continue
        if current_field is None:
            continue
        topic, sep, type_ = stripped.partition(":")
        if not sep:
            continue
        getattr(node, current_field).append(
            NodePort(name=topic.strip(), type=type_.strip())
        )

    return node
