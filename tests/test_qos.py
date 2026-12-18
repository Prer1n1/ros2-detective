"""Parser tests for qos collector, using real `ros2 topic info -v` output as fixtures."""
from __future__ import annotations

from ros2_detective.collectors.qos import QosEndpoint, _parse


# Shape of `ros2 topic info -v /chatter` from demo_nodes_cpp talker + listener on Jazzy.
JAZZY_CHATTER_PUB_AND_SUB = """\
Type: std_msgs/msg/String

Publisher count: 1
Subscription count: 1

Node name: talker
Node namespace: /
Topic type: std_msgs/msg/String
Topic type hash: RIHS01_df668c740482bbd48fb39d76a70dfd4bd59db1288021743503259e948f6b1a18
Endpoint type: PUBLISHER
GID: 01.0f.17.53.27.a7.00.00.00.00.00.00.00.00.14.03.00.00.00.00.00.00.00.00
QoS profile:
  Reliability: RELIABLE
  History (Depth): KEEP_LAST (7)
  Durability: VOLATILE
  Lifespan: Infinite
  Deadline: Infinite
  Liveliness: AUTOMATIC
  Liveliness lease duration: Infinite

Node name: listener
Node namespace: /
Topic type: std_msgs/msg/String
Topic type hash: RIHS01_df668c740482bbd48fb39d76a70dfd4bd59db1288021743503259e948f6b1a18
Endpoint type: SUBSCRIPTION
GID: 01.0f.17.53.28.b8.00.00.00.00.00.00.00.00.15.04.00.00.00.00.00.00.00.00
QoS profile:
  Reliability: BEST_EFFORT
  History (Depth): KEEP_LAST (10)
  Durability: VOLATILE
  Lifespan: Infinite
  Deadline: Infinite
  Liveliness: AUTOMATIC
  Liveliness lease duration: Infinite
"""


def test_parses_publisher_and_subscriber() -> None:
    endpoints = _parse(JAZZY_CHATTER_PUB_AND_SUB, topic="/chatter")
    assert len(endpoints) == 2

    pub, sub = endpoints
    assert pub == QosEndpoint(
        topic="/chatter",
        node_name="/talker",
        endpoint_kind="PUBLISHER",
        reliability="RELIABLE",
        durability="VOLATILE",
        history="KEEP_LAST",
        depth=7,
    )
    assert sub == QosEndpoint(
        topic="/chatter",
        node_name="/listener",
        endpoint_kind="SUBSCRIPTION",
        reliability="BEST_EFFORT",
        durability="VOLATILE",
        history="KEEP_LAST",
        depth=10,
    )


def test_topic_with_no_endpoints_returns_empty() -> None:
    output = """\
Type: std_msgs/msg/String

Publisher count: 0
Subscription count: 0
"""
    assert _parse(output, topic="/orphan") == []


def test_namespaced_node_name_assembled_correctly() -> None:
    output = """\
Publisher count: 1
Subscription count: 0

Node name: arm_controller
Node namespace: /robot_1
Endpoint type: PUBLISHER
QoS profile:
  Reliability: RELIABLE
  History (Depth): KEEP_LAST (10)
  Durability: VOLATILE
"""
    endpoints = _parse(output, topic="/robot_1/joint_commands")
    assert len(endpoints) == 1
    assert endpoints[0].node_name == "/robot_1/arm_controller"


def test_transient_local_durability_captured() -> None:
    output = """\
Node name: static_tf_broadcaster
Node namespace: /
Endpoint type: PUBLISHER
QoS profile:
  Reliability: RELIABLE
  History (Depth): KEEP_LAST (1)
  Durability: TRANSIENT_LOCAL
"""
    endpoints = _parse(output, topic="/tf_static")
    assert len(endpoints) == 1
    assert endpoints[0].durability == "TRANSIENT_LOCAL"
    assert endpoints[0].reliability == "RELIABLE"


def test_blocks_missing_endpoint_type_are_skipped() -> None:
    output = """\
Node name: partial
Node namespace: /
"""
    assert _parse(output, topic="/x") == []


def test_jazzy_history_unknown_captured_verbatim() -> None:
    # Captured 2026-12-17 on ROS2 Jazzy: DDS discovery does not expose history/depth
    # for most endpoints, so Jazzy prints the literal string "UNKNOWN". We record it
    # as the history value (not as a parser failure) so the LLM downstream can note
    # that the policy is not visible, rather than be told KEEP_LAST by mistake.
    output = """\
Node name: listener
Node namespace: /
Endpoint type: SUBSCRIPTION
QoS profile:
  Reliability: RELIABLE
  History (Depth): UNKNOWN
  Durability: VOLATILE
"""
    endpoints = _parse(output, topic="/chatter")
    assert len(endpoints) == 1
    assert endpoints[0].history == "UNKNOWN"
    assert endpoints[0].depth == 0
    assert endpoints[0].reliability == "RELIABLE"
    assert endpoints[0].durability == "VOLATILE"
