"""Parser tests for tf_tree collector, using real view_frames output as fixtures."""
from __future__ import annotations

import pytest

from ros2_detective.collectors.tf_tree import TfCollectError, TfEdge, _parse


# Captured 2026-12-16 on ROS2 Jazzy / Ubuntu 24.04 WSL with a single
# static_transform_publisher (world -> robot).
JAZZY_SINGLE_STATIC = (
    '[INFO] [1797469132.439269805] [view_frames]: Listening to tf data for 5.0 seconds...\n'
    '[INFO] [1797469137.466323090] [view_frames]: Generating graph...\n'
    '[INFO] [1797469137.471327499] [view_frames]: Result:'
    'tf2_msgs.srv.FrameGraph_Response(frame_yaml="robot: \\n  parent: \'world\'\\n'
    '  broadcaster: \'default_authority\'\\n  rate: 10000.000\\n'
    '  most_recent_transform: 0.000000\\n  oldest_transform: 0.000000\\n'
    '  buffer_length: 0.000\\n")\n'
    '[INFO] [1797469137.472987715] [view_frames]: Exporting graph in frames.pdf file...\n'
)


def test_parses_single_static_edge() -> None:
    edges = _parse(JAZZY_SINGLE_STATIC)
    assert len(edges) == 1
    edge = edges[0]
    assert edge == TfEdge(
        parent="world",
        child="robot",
        publish_rate_hz=10000.0,
        publisher_node="default_authority",
        most_recent_transform_sec=0.0,
        buffer_length_sec=0.0,
    )


def test_missing_frame_yaml_raises() -> None:
    with pytest.raises(TfCollectError, match="Could not find frame_yaml"):
        _parse("some log noise with no frame yaml at all")


def test_empty_yaml_returns_empty_list() -> None:
    output = (
        '[INFO] [view_frames]: Result:tf2_msgs.srv.FrameGraph_Response(frame_yaml="")'
    )
    assert _parse(output) == []


def test_jazzy_empty_tree_single_quoted() -> None:
    # Captured 2026-12-17 on ROS2 Jazzy when no TF publishers were running.
    # Jazzy returns single-quoted '[]' here, not a double-quoted dict.
    output = (
        "[INFO] [view_frames]: Result:"
        "tf2_msgs.srv.FrameGraph_Response(frame_yaml='[]')"
    )
    assert _parse(output) == []
