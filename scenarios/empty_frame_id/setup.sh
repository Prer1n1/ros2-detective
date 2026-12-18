#!/bin/bash
# Trigger: static_transform_publisher with an empty frame_id.
# Matches the demo GIF scene in the top-level README.
set -e

pkill -9 -f static_transform 2>/dev/null || true
rm -rf ~/.ros/log/*

ros2 run tf2_ros static_transform_publisher \
    --x 0 --y 0 --z 0 --qx 0 --qy 0 --qz 0 --qw 1 \
    --frame-id "" --child-frame-id base_link 2>&1 | head -5 || true

sleep 1

echo
echo "Broken state ready. Now run:"
echo "  ros2-detective diagnose -q \"static transform publisher won't start\""
