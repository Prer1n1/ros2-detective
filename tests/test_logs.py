"""Parser tests for logs collector, using real ROS2 log text as fixtures."""
from __future__ import annotations

from ros2_detective.collectors.logs import LogEntry, _SEVERITY_ORDER, _parse


# Captured 2026-12-17 on ROS2 Jazzy: a /tf timeout warning and a controller error,
# surrounded by INFO lines that should be filtered out at WARN threshold.
JAZZY_MIXED = (
    "[INFO] [1797549922.408481132] [talker]: Publishing: 'Hello World: 73'\n"
    "[WARN] [1797549923.408481132] [robot_state_publisher]: "
    "Could not find transform from 'base_link' to 'odom'\n"
    "[INFO] [1797549924.408481132] [talker]: Publishing: 'Hello World: 74'\n"
    "[ERROR] [1797549925.112233445] [diff_drive_controller]: "
    "Failed to open serial port /dev/ttyUSB0: No such file or directory\n"
    "[FATAL] [1797549926.999999999] [rviz2]: "
    "Could not initialize OGRE: display not available\n"
)


def test_parses_warn_error_fatal_at_default_threshold() -> None:
    entries = _parse(JAZZY_MIXED, source_file="launch.log", threshold=_SEVERITY_ORDER["WARN"])
    assert len(entries) == 3
    assert [e.severity for e in entries] == ["WARN", "ERROR", "FATAL"]
    assert entries[0] == LogEntry(
        source_file="launch.log",
        line_number=2,
        severity="WARN",
        timestamp=1797549923.408481132,
        node="robot_state_publisher",
        message="Could not find transform from 'base_link' to 'odom'",
    )


def test_error_threshold_filters_out_warn() -> None:
    entries = _parse(JAZZY_MIXED, source_file="launch.log", threshold=_SEVERITY_ORDER["ERROR"])
    assert [e.severity for e in entries] == ["ERROR", "FATAL"]


def test_debug_threshold_keeps_info_too() -> None:
    entries = _parse(JAZZY_MIXED, source_file="launch.log", threshold=_SEVERITY_ORDER["DEBUG"])
    assert [e.severity for e in entries] == ["INFO", "WARN", "INFO", "ERROR", "FATAL"]


def test_malformed_lines_are_skipped() -> None:
    # Python tracebacks, blank lines, and raw node stderr often appear in log files.
    output = (
        "Traceback (most recent call last):\n"
        '  File "/opt/ros/jazzy/lib/python3.12/site-packages/foo.py", line 42, in bar\n'
        "    raise RuntimeError('boom')\n"
        "RuntimeError: boom\n"
        "\n"
        "[WARN] [1797549930.0] [foo]: finally a real warning\n"
    )
    entries = _parse(output, source_file="foo-stderr.log", threshold=_SEVERITY_ORDER["WARN"])
    assert len(entries) == 1
    assert entries[0].severity == "WARN"
    assert entries[0].message == "finally a real warning"
    assert entries[0].line_number == 6


def test_line_numbers_are_1_indexed() -> None:
    output = (
        "[INFO] [1797549920.0] [n]: first\n"
        "[WARN] [1797549921.0] [n]: second\n"
    )
    entries = _parse(output, source_file="x.log", threshold=_SEVERITY_ORDER["WARN"])
    assert entries[0].line_number == 2


def test_empty_node_name_captured_as_none() -> None:
    # Captured 2026-12-17: `ros2 run tf2_ros static_transform_publisher --frame-id ""`
    # died before setting a node name, so ROS2 wrote `[]:` for the node field.
    output = (
        "[ERROR] [1797551801.589930436] []: "
        "error parsing command line arguments: Extra unparsed arguments on command-line\n"
    )
    entries = _parse(output, source_file="static_transform_publisher.log",
                     threshold=_SEVERITY_ORDER["WARN"])
    assert len(entries) == 1
    assert entries[0].severity == "ERROR"
    assert entries[0].node is None
    assert entries[0].message.startswith("error parsing command line arguments")
