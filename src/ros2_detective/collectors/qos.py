"""Parse QoS profiles per topic from `ros2 topic info -v`. Week 1 Day 4."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class QosProfile:
    topic: str
    reliability: str          # "RELIABLE" | "BEST_EFFORT"
    durability: str           # "TRANSIENT_LOCAL" | "VOLATILE"
    history: str              # "KEEP_LAST" | "KEEP_ALL"
    depth: int
    endpoint_kind: str        # "publisher" | "subscriber"


def collect() -> list[QosProfile]:
    """Return a QoS profile per endpoint on every topic in the graph."""
    raise NotImplementedError("Week 1 Day 4")
