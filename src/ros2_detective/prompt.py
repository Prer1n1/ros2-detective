"""Build the LLM prompt from collected ROS2 context. Wired in Week 2."""
from __future__ import annotations

SYSTEM_PROMPT = """You are an expert ROS2 systems engineer diagnosing robot failures.
You receive a structured context dump (TF tree, node graph, QoS, params, logs).
Return JSON with keys: root_cause, why, fix_command, confidence (0-1).
Be specific: cite file:line when the context provides it. If uncertain, say so."""


def build_prompt(context: dict, user_question: str | None = None) -> str:
    """Render the collected context + optional user hint into a prompt string."""
    raise NotImplementedError("Week 2, Day 8-9")
