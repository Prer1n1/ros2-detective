"""Parser tests for params collector, using real `ros2 param dump` output as fixtures."""
from __future__ import annotations

from ros2_detective.collectors.params import _parse


# Shape of `ros2 param dump /talker` from demo_nodes_cpp talker on Jazzy.
JAZZY_TALKER_DUMP = """\
/talker:
  ros__parameters:
    use_sim_time: false
"""


def test_parses_single_param_node() -> None:
    params = _parse(JAZZY_TALKER_DUMP, node_name="/talker")
    assert params == {"use_sim_time": False}


def test_parses_multiple_typed_params() -> None:
    # A node with a mix of value types: bool, int, float, string, list.
    output = """\
/robot_controller:
  ros__parameters:
    use_sim_time: false
    max_velocity: 1.5
    wheel_count: 4
    frame_id: base_link
    joint_names:
      - wheel_fl
      - wheel_fr
      - wheel_rl
      - wheel_rr
"""
    params = _parse(output, node_name="/robot_controller")
    assert params == {
        "use_sim_time": False,
        "max_velocity": 1.5,
        "wheel_count": 4,
        "frame_id": "base_link",
        "joint_names": ["wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"],
    }


def test_wrong_node_name_returns_none() -> None:
    # If the dump's top-level key does not match the node we asked for, something
    # upstream is confused — do not silently return another node's params.
    assert _parse(JAZZY_TALKER_DUMP, node_name="/listener") is None


def test_empty_output_returns_none() -> None:
    assert _parse("", node_name="/talker") is None


def test_malformed_yaml_returns_none() -> None:
    # Unbalanced quotes / invalid indentation — should not crash the collector.
    bad = "/talker:\n  ros__parameters:\n    key: 'unterminated\n"
    assert _parse(bad, node_name="/talker") is None


def test_missing_ros_parameters_key_returns_none() -> None:
    # Dump has the node key but no `ros__parameters` subkey.
    output = "/talker:\n  some_other_key: 42\n"
    assert _parse(output, node_name="/talker") is None
