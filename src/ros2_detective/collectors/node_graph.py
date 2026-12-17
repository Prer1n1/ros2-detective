"""Parse `ros2 node list` + `ros2 node info` per node. Week 1 Day 3."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class NodeInfo:
    name: str
    namespace: str
    publishers: list[tuple[str, str]] = field(default_factory=list)   # (topic, type)
    subscribers: list[tuple[str, str]] = field(default_factory=list)
    services: list[tuple[str, str]] = field(default_factory=list)


def collect() -> list[NodeInfo]:
    """Return one NodeInfo per node currently on the ROS graph."""
    raise NotImplementedError("Week 1 Day 3")
