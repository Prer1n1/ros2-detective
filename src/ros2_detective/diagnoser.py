"""Call the LLM with the assembled prompt and parse its response. Wired in Week 2."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Diagnosis:
    root_cause: str
    why: str
    fix_command: str
    confidence: float


def diagnose(context: dict, model: str = "claude-sonnet-5-5") -> Diagnosis:
    """Run the full pipeline: prompt -> LLM -> parsed Diagnosis."""
    raise NotImplementedError("Week 2, Day 13")
