# Scenario: topic_mismatch

A classic silent ROS2 bug: a talker publishes to `/chatter` and a listener subscribes to `/foo` (typo, copy-paste error, or stale remapping). No error is logged — the listener just waits forever.

This scenario shows `ros2-detective`'s value on silent bugs: the diagnoser has to reason over `node_graph` and `qos` because the logs are clean.

## What ros2-detective sees

- `tf_tree`: empty (not TF-related)
- `node_graph`: `/talker` publishes `/chatter`; `/listener` subscribes to `/foo`
- `qos`: both topics have endpoints but no matching publisher/subscriber pair
- `logs`: clean

## Expected diagnosis

Root cause: topic name mismatch between talker (`/chatter`) and listener (`/foo`). Fix: run the listener with a topic remap (`--ros-args -r foo:=chatter`) or align the topic name at the source.

## Reproduce

```bash
./setup.sh
ros2-detective diagnose -q "my listener isn't receiving any messages"
# when done:
./teardown.sh
```
