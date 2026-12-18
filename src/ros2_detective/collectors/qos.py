"""Collect per-topic QoS profiles by shelling out to `ros2 topic list` + `ros2 topic info -v`."""
from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass


@dataclass
class QosEndpoint:
    topic: str              # e.g. "/chatter"
    node_name: str          # fully-namespaced, e.g. "/robot_1/arm_controller"
    endpoint_kind: str      # "PUBLISHER" | "SUBSCRIPTION"
    reliability: str        # "RELIABLE" | "BEST_EFFORT" | "SYSTEM_DEFAULT" | ...
    durability: str         # "VOLATILE" | "TRANSIENT_LOCAL" | "SYSTEM_DEFAULT" | ...
    history: str            # "KEEP_LAST" | "KEEP_ALL" | "SYSTEM_DEFAULT" | ...
    depth: int


class QosCollectError(RuntimeError):
    """`ros2 topic list` failed in a way we cannot recover from."""


# Per-endpoint block in `ros2 topic info -v`:
#   Node name: talker
#   Node namespace: /
#   Topic type: std_msgs/msg/String
#   Endpoint type: PUBLISHER
#   ...
#   QoS profile:
#     Reliability: RELIABLE
#     History (Depth): KEEP_LAST (7)
#     Durability: VOLATILE
#     ...
_FIELD_PATTERNS = {
    "node_name": re.compile(r"Node name:\s*(\S+)"),
    "namespace": re.compile(r"Node namespace:\s*(\S+)"),
    "endpoint_kind": re.compile(r"Endpoint type:\s*(\S+)"),
    "reliability": re.compile(r"Reliability:\s*(\S+)"),
    "durability": re.compile(r"Durability:\s*(\S+)"),
}
_HISTORY_RE = re.compile(r"History\s*\(Depth\):\s*(\S+)(?:\s*\((\d+)\))?")


def collect(per_topic_timeout_sec: int = 10, list_timeout_sec: int = 10) -> list[QosEndpoint]:
    """Return one QosEndpoint per (topic, publisher|subscriber) in the graph.

    Topics that fail or time out are reported on stderr and skipped — the empty-brackets
    incident with logs taught us not to drop subprocess failures silently.
    """
    try:
        listing = subprocess.run(
            ["ros2", "topic", "list"],
            capture_output=True,
            text=True,
            timeout=list_timeout_sec,
        )
    except subprocess.TimeoutExpired as exc:
        raise QosCollectError(
            f"`ros2 topic list` timed out after {list_timeout_sec}s"
        ) from exc

    if listing.returncode != 0:
        raise QosCollectError(
            f"`ros2 topic list` exited {listing.returncode}; stderr:\n{listing.stderr.strip()}"
        )

    topics = [line.strip() for line in listing.stdout.splitlines() if line.strip()]

    endpoints: list[QosEndpoint] = []
    for topic in topics:
        try:
            info = subprocess.run(
                ["ros2", "topic", "info", "-v", topic],
                capture_output=True,
                text=True,
                timeout=per_topic_timeout_sec,
            )
        except subprocess.TimeoutExpired:
            sys.stderr.write(
                f"warning: `ros2 topic info -v {topic}` timed out after {per_topic_timeout_sec}s\n"
            )
            continue
        if info.returncode != 0:
            sys.stderr.write(
                f"warning: `ros2 topic info -v {topic}` exited {info.returncode}; "
                f"stderr:\n{info.stderr.strip()}\n"
            )
            continue
        endpoints.extend(_parse(info.stdout, topic=topic))
    return endpoints


def _parse(output: str, topic: str) -> list[QosEndpoint]:
    """Parse one `ros2 topic info -v <topic>` block into zero or more QosEndpoints."""
    blocks = re.split(r"(?m)^(?=Node name:)", output)
    endpoints: list[QosEndpoint] = []
    for block in blocks:
        if "Node name:" not in block or "Endpoint type:" not in block:
            continue

        fields: dict[str, str] = {}
        for key, pattern in _FIELD_PATTERNS.items():
            m = pattern.search(block)
            fields[key] = m.group(1) if m else ""

        history_match = _HISTORY_RE.search(block)
        history = history_match.group(1) if history_match else ""
        depth = int(history_match.group(2)) if history_match and history_match.group(2) else 0

        namespace = fields.get("namespace", "/")
        name = fields.get("node_name", "")
        if name.startswith("/"):
            full_name = name
        elif namespace in ("", "/"):
            full_name = f"/{name}"
        else:
            full_name = f"{namespace.rstrip('/')}/{name}"

        endpoints.append(
            QosEndpoint(
                topic=topic,
                node_name=full_name,
                endpoint_kind=fields["endpoint_kind"],
                reliability=fields["reliability"],
                durability=fields["durability"],
                history=history,
                depth=depth,
            )
        )
    return endpoints
