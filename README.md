# ros2-detective

Plain-English diagnosis for broken ROS2 robots. One command collects your TF tree, node graph, QoS profiles, parameters, and recent logs, sends them to an LLM with the right context, and tells you the root cause and the fix.

> Status: pre-alpha. Four shippable milestones, no calendar — see [PLAN.md](PLAN.md). Public launch at M3.

## Why

When a ROS2 robot breaks, engineers spend 2-6 hours running `ros2 topic echo`, `ros2 node list`, and `ros2 param dump` across four terminals before they find the cause. `ros2 doctor` only catches trivial issues. Visual tools (rqt, Foxglove) show data but don't interpret it. Existing LLM wrappers (ROSA, etc.) are general chatbots, not diagnostic tools.

## What it does

```
$ ros2-detective diagnose

Root cause: base_link -> odom transform publishing at 2 Hz;
Nav2 requires >= 10 Hz.

Why: robot_state_publisher has publish_frequency=2.0
(bringup.launch.py:42, changed in commit a4f1c2b).

Fix: set publish_frequency=30.0 in bringup.launch.py:42
then: ros2 launch my_bot bringup.launch.py
```

## v0.1 scope

- One failure family: TF tree timing / transform errors.
- One LLM backend: Anthropic Claude (API key via env).
- One target platform: ROS2 Humble on Ubuntu 22.04 (and WSL2).

Everything else is v0.2+.

## Benchmark

`ROSBench-Fault` (ships at M4): 30 real ROS2 bugs scraped from merged GitHub PRs with ground-truth fixes. Leaderboard in `benchmark/README.md`.

## Install (not yet published)

```
pip install -e .
export ANTHROPIC_API_KEY=sk-...
ros2-detective diagnose
```

## License

MIT
