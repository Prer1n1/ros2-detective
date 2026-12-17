"""Collect TF tree structure + publish rates by shelling out to tf2_tools view_frames."""
from __future__ import annotations

import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class TfEdge:
    parent: str
    child: str
    publish_rate_hz: float
    publisher_node: str
    most_recent_transform_sec: float
    buffer_length_sec: float


class TfCollectError(RuntimeError):
    """view_frames failed or returned no parsable frame_yaml."""


# view_frames prints: ... Result:tf2_msgs.srv.FrameGraph_Response(frame_yaml="...")
# Jazzy uses double quotes when the YAML has newlines, single quotes when it's '[]'.
_FRAME_YAML_RE = re.compile(r"""frame_yaml=(['"])(.*?)\1\)""", re.DOTALL)


def collect(timeout_sec: int = 20) -> list[TfEdge]:
    """Run `ros2 run tf2_tools view_frames` and return the parsed TF edges.

    Takes ~5s because view_frames listens on /tf for that long before exporting.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            [
                "ros2", "run", "tf2_tools", "view_frames",
                "-o", str(Path(tmpdir) / "frames"),
            ],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            cwd=tmpdir,
        )
    return _parse(result.stdout + "\n" + result.stderr)


def _parse(output: str) -> list[TfEdge]:
    match = _FRAME_YAML_RE.search(output)
    if not match:
        raise TfCollectError(
            f"Could not find frame_yaml in view_frames output. First 500 chars:\n"
            f"{output[:500]}"
        )
    raw = match.group(2).encode("utf-8").decode("unicode_escape")
    data = yaml.safe_load(raw)
    # Jazzy returns '[]' (an empty list) when no frames are being broadcast.
    if not data or isinstance(data, list):
        return []

    edges: list[TfEdge] = []
    for child, info in data.items():
        edges.append(
            TfEdge(
                parent=str(info.get("parent", "")),
                child=str(child),
                publish_rate_hz=float(info.get("rate", 0.0)),
                publisher_node=str(info.get("broadcaster", "")),
                most_recent_transform_sec=float(info.get("most_recent_transform", 0.0)),
                buffer_length_sec=float(info.get("buffer_length", 0.0)),
            )
        )
    return edges
