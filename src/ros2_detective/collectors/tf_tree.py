"""Parse `tf2_tools view_frames` + `ros2 topic hz /tf` into structured edges. Week 1 Day 2."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class TfEdge:
    parent: str
    child: str
    publish_rate_hz: float | None
    last_timestamp: float | None
    publisher_node: str | None


def collect() -> list[TfEdge]:
    """Shell out to tf2_tools, parse, return edges."""
    raise NotImplementedError("Week 1 Day 2")
