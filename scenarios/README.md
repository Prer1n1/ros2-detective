# scenarios/

Reproducible ROS2 failure scenarios for trying out `ros2-detective` without a real broken robot. Each subdirectory has a `setup.sh` that creates a known broken state, and a `README.md` explaining what should happen when you diagnose it.

Run any scenario from WSL inside the project's venv:

```bash
cd scenarios/<scenario>
./setup.sh
ros2-detective diagnose -q "<a question in your own words>"
```

## Available scenarios

- [`empty_frame_id/`](empty_frame_id/) — `static_transform_publisher` crashes during argument parsing because `--frame-id` is an empty string. Logs contain an ERROR; the diagnoser catches it from the log line. Same scene as the top-level demo GIF.
- [`topic_mismatch/`](topic_mismatch/) — talker publishes to `/chatter`, listener subscribes to `/foo`. No messages flow; nothing is logged. The diagnoser has to reason over `node_graph` and `qos` because the logs are clean.

## Roadmap

v0.1 focuses on the TF / transform family. Planned additions: `stale_tf`, `slow_tf_rate`, `duplicate_tf_publisher`, `wrong_frame_order`. See `PLAN.md` for the broader M4 benchmark that will formalize ground-truth fixes.
