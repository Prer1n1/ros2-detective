"""Smart tail of ~/.ros/log/latest/: WARN/ERROR lines + context. Week 1 Day 5."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class LogSnippet:
    source_file: str
    line_number: int
    severity: str             # "DEBUG" | "INFO" | "WARN" | "ERROR" | "FATAL"
    timestamp: float
    node: str | None
    message: str
    context_lines: list[str]  # ~5 lines surrounding the match


def collect(
    log_root: Path | None = None,
    max_snippets: int = 200,
) -> list[LogSnippet]:
    """Scan ~/.ros/log/latest/ and return up to max_snippets WARN+ snippets with context."""
    raise NotImplementedError("Week 1 Day 5")
