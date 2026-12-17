"""Parser tests for node_graph collector, using real `ros2 node info` output as fixtures."""
from __future__ import annotations

from ros2_detective.collectors.node_graph import NodeInfo, NodePort, _parse


# Shape of `ros2 node info /talker` from a demo_nodes_cpp talker on Jazzy.
JAZZY_TALKER = """\
/talker
  Subscribers:
    /parameter_events: rcl_interfaces/msg/ParameterEvent
  Publishers:
    /chatter: std_msgs/msg/String
    /parameter_events: rcl_interfaces/msg/ParameterEvent
    /rosout: rcl_interfaces/msg/Log
  Service Servers:
    /talker/describe_parameters: rcl_interfaces/srv/DescribeParameters
    /talker/get_parameters: rcl_interfaces/srv/GetParameters
  Service Clients:

  Action Servers:

  Action Clients:

"""


def test_parses_talker_node() -> None:
    node = _parse(JAZZY_TALKER)
    assert node.name == "/talker"
    assert node.subscribers == [
        NodePort(name="/parameter_events", type="rcl_interfaces/msg/ParameterEvent"),
    ]
    assert node.publishers == [
        NodePort(name="/chatter", type="std_msgs/msg/String"),
        NodePort(name="/parameter_events", type="rcl_interfaces/msg/ParameterEvent"),
        NodePort(name="/rosout", type="rcl_interfaces/msg/Log"),
    ]
    assert node.service_servers == [
        NodePort(name="/talker/describe_parameters", type="rcl_interfaces/srv/DescribeParameters"),
        NodePort(name="/talker/get_parameters", type="rcl_interfaces/srv/GetParameters"),
    ]
    assert node.service_clients == []
    assert node.action_servers == []
    assert node.action_clients == []


def test_empty_sections_produce_empty_lists() -> None:
    output = """\
/lonely
  Subscribers:

  Publishers:

  Service Servers:

  Service Clients:

  Action Servers:

  Action Clients:

"""
    node = _parse(output)
    assert node == NodeInfo(name="/lonely")


def test_namespaced_node_name_preserved() -> None:
    output = """\
/robot_1/arm_controller
  Subscribers:
    /robot_1/joint_states: sensor_msgs/msg/JointState
  Publishers:

  Service Servers:

  Service Clients:

  Action Servers:

  Action Clients:

"""
    node = _parse(output)
    assert node.name == "/robot_1/arm_controller"
    assert node.subscribers == [
        NodePort(name="/robot_1/joint_states", type="sensor_msgs/msg/JointState"),
    ]


def test_malformed_entry_lines_are_skipped() -> None:
    output = """\
/weird
  Publishers:
    /ok_topic: std_msgs/msg/String
    this_line_has_no_colon_and_should_be_skipped
    /also_ok: std_msgs/msg/Int32
  Subscribers:

  Service Servers:

  Service Clients:

  Action Servers:

  Action Clients:

"""
    node = _parse(output)
    assert node.publishers == [
        NodePort(name="/ok_topic", type="std_msgs/msg/String"),
        NodePort(name="/also_ok", type="std_msgs/msg/Int32"),
    ]
