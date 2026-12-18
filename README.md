# ros2-detective

Plain-English root cause and fix for broken ROS2 robots. One command collects your TF tree, node graph, QoS profiles, parameters, and recent logs, hands them to Claude with the right context, and tells you what's wrong and how to fix it.

![demo](docs/demo.gif)

## The problem

When a ROS2 robot breaks, engineers burn hours across four terminals running `ros2 topic echo`, `ros2 node list`, `ros2 param dump`, and `tf2_echo` before they find the cause. `ros2 doctor` only catches trivial issues. Visual tools (rqt, Foxglove) show data but don't interpret it. Existing LLM wrappers (ROSA and friends) are general chatbots, not diagnostic tools.

## How it works

`ros2-detective` has two commands:

- **`collect`** — snapshots the robot's state into one JSON file. No LLM, no network, no key required. Useful on its own for bug reports.
- **`diagnose`** — takes that snapshot (or collects a fresh one), sends it to Claude with a ROS2-aware prompt, and returns a root cause + fix command + confidence.

What the context layer gathers:

| Collector | Source |
|-----------|--------|
| `tf_tree` | `tf2_tools view_frames` |
| `node_graph` | `ros2 node list` + `ros2 node info` |
| `qos` | `ros2 topic list` + `ros2 topic info -v` |
| `params` | `ros2 param dump <node>` |
| `logs` | last 200 lines across `~/.ros/log/` |

The novelty is the context assembly, not the LLM call.

## Install

Not yet on PyPI. Install from source:

```bash
git clone https://github.com/Prer1n1/ros2-detective.git
cd ros2-detective
pip install -e .
export ANTHROPIC_API_KEY=sk-ant-...
```

Requires ROS2 Jazzy on Ubuntu 24.04 (or WSL2) and Python 3.10+.

## Usage

```bash
# Collect a snapshot of the current robot state
ros2-detective collect > snapshot.json

# Diagnose the current state with a free-form question
ros2-detective diagnose -q "my listener isn't receiving messages"

# Diagnose from a saved snapshot (no re-collection)
ros2-detective diagnose -f snapshot.json
```

## v0.1 scope

- One failure family: TF tree timing and transform errors.
- One LLM backend: Anthropic Claude (`claude-opus-5-5` by default; `--model` overrides).
- One target platform: ROS2 Jazzy on Ubuntu 24.04 / WSL2.

Everything else is v0.2+.

## Benchmark

`ROSBench-Fault` (M4, not shipped yet): 30 real ROS2 bugs scraped from merged GitHub PRs with ground-truth fixes. Leaderboard at `benchmark/README.md` once published.

## License

MIT
