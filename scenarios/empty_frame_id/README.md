# Scenario: empty_frame_id

A `static_transform_publisher` is launched with an empty `--frame-id` string (a common accidental shell-expansion bug when a `${FRAME}` variable is unset). It fails during argument parsing before ROS2 can initialize the node, and leaves an ERROR line in `~/.ros/log/`.

This is the scenario used to record the demo GIF in the top-level README.

## What ros2-detective sees

- `tf_tree`: empty
- `node_graph`: empty (process died before registering)
- `logs`: an ERROR line `error parsing command line arguments: Frame id must not be empty`, with an empty node name because the node never initialized

## Expected diagnosis

Root cause: empty `frame_id` prevented argument parsing. Fix: relaunch with a non-empty `--frame-id`, e.g. `base_link`.

## Reproduce

```bash
./setup.sh
ros2-detective diagnose -q "static transform publisher won't start"
```
