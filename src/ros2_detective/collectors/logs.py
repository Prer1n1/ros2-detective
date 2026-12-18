"""Scan ~/.ros/log/latest/ for WARN+ entries and return them as structured records."""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class LogEntry:
    source_file: str      # basename, e.g. "launch.log"
    line_number: int      # 1-indexed within source_file
    severity: str         # "WARN" | "ERROR" | "FATAL"
    timestamp: float      # unix seconds, parsed from the log line
    node: str | None      # may be missing on some lines
    message: str


_SEVERITY_ORDER = {"DEBUG": 0, "INFO": 1, "WARN": 2, "ERROR": 3, "FATAL": 4}

# Standard ROS2 CLI log line:
#   [WARN] [1797549922.408481132] [talker]: Publishing: 'Hello World: 73'
# A process that dies before its node name is set logs with empty brackets:
#   [ERROR] [1797551801.589930436] []: error parsing command line arguments: ...
# so the node group tolerates an empty value.
_LINE_RE = re.compile(
    r"^\[(DEBUG|INFO|WARN|ERROR|FATAL)\]\s+"
    r"\[(\d+\.\d+)\]\s+"
    r"\[([^\]]*)\]:\s*"
    r"(.*)$"
)


def _default_log_root() -> Path:
    """Where ROS2 writes logs: $ROS_LOG_DIR, else ~/.ros/log."""
    env = os.environ.get("ROS_LOG_DIR")
    if env:
        return Path(env)
    return Path.home() / ".ros" / "log"


def collect(
    log_root: Path | None = None,
    max_entries: int = 100,
    min_severity: str = "WARN",
) -> list[LogEntry]:
    """Return up to max_entries WARN+ entries from the ROS2 log root.

    Covers both layouts ROS2 uses:
      - `ros2 run`    → writes directly to <log_root>/<name>_<pid>_<ts>.log
      - `ros2 launch` → writes to <log_root>/<session>/*.log with a `latest` symlink
    If the log_root does not exist at all, returns []. Entries are sorted by filename
    (which embeds the timestamp), then truncated to the last max_entries so the newest
    events are always included.
    """
    root = log_root if log_root is not None else _default_log_root()
    if not root.exists():
        return []

    threshold = _SEVERITY_ORDER.get(min_severity.upper(), _SEVERITY_ORDER["WARN"])

    log_files: list[Path] = sorted(root.glob("*.log"))
    latest = root / "latest"
    if latest.exists():
        log_files.extend(sorted(latest.glob("*.log")))

    entries: list[LogEntry] = []
    for log_file in log_files:
        try:
            text = log_file.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            sys.stderr.write(f"warning: could not read {log_file}: {exc}\n")
            continue
        entries.extend(_parse(text, source_file=log_file.name, threshold=threshold))

    return entries[-max_entries:]


def _parse(text: str, source_file: str, threshold: int) -> list[LogEntry]:
    """Parse a log file's contents into entries at or above the severity threshold."""
    out: list[LogEntry] = []
    for i, line in enumerate(text.splitlines(), start=1):
        m = _LINE_RE.match(line)
        if not m:
            continue
        severity = m.group(1)
        if _SEVERITY_ORDER[severity] < threshold:
            continue
        node_str = m.group(3)
        out.append(
            LogEntry(
                source_file=source_file,
                line_number=i,
                severity=severity,
                timestamp=float(m.group(2)),
                node=node_str if node_str else None,
                message=m.group(4),
            )
        )
    return out
