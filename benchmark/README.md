# ROSBench-Fault v0.1

A benchmark of real ROS2 bugs scraped from merged GitHub PRs, with ground-truth fixes, for evaluating LLM-powered diagnostic tools.

Populated at M4 (see `PLAN.md`).

## Layout (populated at M4)

```
benchmark/
  bugs/
    nav2_0001/
      context.json           # tf dump + node graph + logs at time of failure
      ground_truth.json      # {root_cause, fix_command, source_pr_url}
    moveit2_0017/
      ...
  harness.py                 # feeds each bug.context to ros2-detective; scores
  leaderboard.md             # ros2-detective vs baselines
```

## Metrics

- **Root-cause accuracy:** does the predicted root cause match the ground truth category?
- **Fix-command accuracy:** does the predicted fix command match the ground-truth PR diff?

## Baselines

- Random guess over known failure categories
- `ros2 doctor` output as root cause
- Bare Claude Sonnet without the collector context layer

Target: ros2-detective beats bare-Claude by >=2x on root-cause accuracy.
