"""Smoke tests for the collector stubs. Real tests land during Week 1."""
from __future__ import annotations

import pytest

from ros2_detective.collectors import logs, node_graph, params, qos, tf_tree


@pytest.mark.parametrize("module", [tf_tree, node_graph, qos, params, logs])
def test_collector_has_collect(module) -> None:
    assert callable(module.collect)
