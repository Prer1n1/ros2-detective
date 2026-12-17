# ros2-detective — ship plan

No calendar. Four milestones. Ship each the moment its exit criterion is met.

The MVP is M3 (public launch). M4 is credibility. Everything else is v0.2+.

---

## M0 — Scaffold works locally (today)

Exit criterion: on your Windows / WSL box, these four commands all succeed.

```bash
cd ros2-detective
python -m venv .venv && source .venv/bin/activate   # PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
ros2-detective --version        # prints 0.0.1
ros2-detective collect          # prints empty-but-valid JSON
pytest                          # 5 passing smoke tests
```

Then: `git init`, first commit, push to a **private** GitHub repo.

---

## M1 — The context collector is real

Exit criterion: `ros2-detective collect > ctx.json` run against a healthy ROS2 Jazzy environment on WSL2 Ubuntu 24.04 (even a minimal `static_transform_publisher`) produces a JSON file under 50 KB that you, reading it, would call "an accurate snapshot of what this robot is doing."

What to build (do in this order, commit after each):

1. `collectors/tf_tree.py` — shell out to `tf2_tools view_frames` and `ros2 topic hz /tf`, return edges with publish rates.
2. `collectors/logs.py` — smart tail of `~/.ros/log/latest/`: WARN/ERROR lines + 5 lines of context.
3. `collectors/node_graph.py` — `ros2 node list` + `ros2 node info` per node.
4. `collectors/qos.py` — `ros2 topic info -v` per topic.
5. `collectors/params.py` — `ros2 param dump`.
6. Wire all five into `cli.py:collect()`. Replace the empty dict with real data.

**Skip-for-MVP note:** If any single collector is taking more than a day, ship M1 with just `tf_tree` + `logs`. Those two are enough context to diagnose the one scenario in M2. The other three can land before M4.

Flip repo to **public** when M1 ships. No announcement.

---

## M2 — The diagnoser works on one real failure

Exit criterion: you can start a minimal broken scenario (slow TF publish rate from `static_transform_publisher` or a tiny custom publisher), run `ros2-detective diagnose`, and get back root cause + fix that are correct on first try. Reproducible from a clean shell.

What to build:

1. Pick **one** failure scenario and reproduce it cleanly in a launch file: `robot_state_publisher` set to `publish_frequency: 2.0` (Nav2 needs ≥10 Hz).
2. `prompt.py` — few-shot prompt with 2-3 worked examples. Output format: JSON `{root_cause, why, fix_command, confidence}`.
3. `diagnoser.py` — Claude Sonnet call, parse response into the `Diagnosis` dataclass.
4. `report.py` — render as a rich panel.
5. Wire into `cli.py:diagnose()`.

Iterate the prompt until this one scenario diagnoses correctly 5/5 runs.

---

## M3 — Public launch (MVP ships)

Exit criterion: a stranger can `pip install ros2-detective`, set their API key, and get a correct diagnosis on a broken TurtleBot3 in under 5 minutes.

What to build:

1. Expand to 3-4 more TF-family scenarios so the tool doesn't look one-trick. Suggested: missing publisher, stale publisher (crashed), duplicate publisher, typo in frame name.
2. Record the 15-second GIF: broken robot → `ros2-detective diagnose` → root cause + fix on screen. **This GIF is 80% of your star-conversion rate.** Redo it until it is tight.
3. Polish README with the GIF at the top, install, example, scope note ("v0.1 covers TF-family failures").
4. Publish to PyPI: `python -m build && twine upload dist/*`.
5. **Launch day:** Show HN, r/ROS, ROS Discourse "Show and tell" category, Open Robotics discuss list. DM PI, Remedy, Genesis AI, Mind Robotics contacts with the link.

v0.1.0 tag. This is the public launch.

---

## M4 — ROSBench-Fault published

Exit criterion: `benchmark/leaderboard.md` shows ros2-detective beating baseline (bare Claude without the collector layer) by ≥2x on root-cause accuracy over 30 real bugs.

What to build:

1. Scrape ROS2-related GitHub (Nav2, moveit2, robot_state_publisher, tf2) for closed issues linked to merged PRs that fix a TF-family bug. Target: 50 candidates, filter to 30 reproducible.
2. For each, capture failure context + ground-truth fix (PR diff).
3. `benchmark/harness.py` — feed each context to `ros2-detective`, score against ground truth.
4. Write `benchmark/README.md` leaderboard. Include baselines: random guess, `ros2 doctor`, bare Claude without collector.
5. Announce: blog post with the number ("73% root-cause accuracy on 30 real ROS2 bugs"). This is the artifact academics and companies cite.

---

## Not in v0.1 (backlog)

- Fault families beyond TF (QoS mismatch, lifecycle, DDS discovery, Nav2 planner)
- Local LLM support (Ollama, llama.cpp)
- IDE integration
- CI/CD hook mode ("run on every PR")
- Multi-turn follow-up
- Agent mode that applies fixes automatically
