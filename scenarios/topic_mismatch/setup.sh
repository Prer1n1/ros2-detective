#!/bin/bash
# Talker publishes on /chatter; listener subscribes to /foo. No messages flow.
# Both nodes run, nothing errors out — the bug is only visible in node_graph + qos.
set -e

pkill -9 -f demo_nodes_cpp 2>/dev/null || true
rm -rf ~/.ros/log/*

ros2 run demo_nodes_cpp talker > /dev/null 2>&1 &
TALKER_PID=$!

ros2 run demo_nodes_cpp listener --ros-args -r chatter:=foo > /dev/null 2>&1 &
LISTENER_PID=$!

sleep 3

echo "Broken state ready. talker PID=$TALKER_PID, listener PID=$LISTENER_PID"
echo
echo "Now run:"
echo "  ros2-detective diagnose -q \"my listener isn't receiving any messages\""
echo
echo "When done:"
echo "  ./teardown.sh"
