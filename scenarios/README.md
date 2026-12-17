# scenarios/

Hand-crafted ROS2 failure scenarios used to validate the diagnoser at M2 and M3 (see `PLAN.md`).

Each scenario is a self-contained reproduction of one TF-family bug: a `docker-compose.yml` or ROS2 launch file that, when run, produces a known failure mode with a known fix.

Layout (populated at M2-M3):

```
scenarios/
  tf_missing_publisher/
    README.md              # what breaks, expected diagnosis, expected fix
    launch.py              # reproduces the bug
    expected.json          # ground-truth {root_cause, fix_command}
  tf_stale_publisher/
    ...
  tf_slow_rate/
    ...
```

Target at M3: 4-5 TF-family scenarios covering missing publisher, stale publisher, slow publish rate, duplicate publisher, and frame-name typo.
