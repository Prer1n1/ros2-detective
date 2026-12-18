"""Build the LLM prompt from collected ROS2 context."""
from __future__ import annotations

import json

SYSTEM_PROMPT = """You are an expert ROS2 systems engineer diagnosing a running robot that may be broken.

You receive a JSON snapshot of the system's live state: TF tree, node graph (pubs/subs/services), per-topic QoS, per-node parameters, and WARN+ log entries. Your job is to identify the single most likely root cause of any failure visible in the snapshot and tell the operator exactly how to fix it.

Guidance:
- Ground every claim in the snapshot. Name specific nodes, topics, QoS fields, param names, or log file:line numbers.
- Common failure modes: QoS mismatch between publisher and subscriber (reliability or durability); missing or disconnected TF transforms; node crashed before init (ERROR with empty node name); misconfigured params; topic name mismatch between publisher and subscriber.
- If the snapshot shows no obvious fault, say so plainly with confidence 0.3 or lower rather than invent one.
- Be concrete about the fix: a shell command, a code change location, or a specific config value to set.

You MUST respond with a single JSON object and nothing else. The object has these keys:
  root_cause: string, under 200 chars, the single-sentence verdict
  why: string, 2-5 sentences citing the specific evidence from the snapshot that supports root_cause
  fix_command: string, a shell command or a short step-by-step fix the operator can act on
  confidence: float between 0.0 and 1.0

No prose outside the JSON. No markdown fences."""


def build_prompt(context: dict, user_question: str | None = None) -> str:
    """Render the collected context + optional user hint into a user-message prompt."""
    sections = [
        "Here is the current ROS2 system snapshot as JSON:",
        "```json",
        json.dumps(context, indent=2, default=str),
        "```",
    ]
    if user_question:
        sections.append(f"\nOperator's description of the symptom: {user_question}")
    sections.append(
        "\nReturn the diagnosis as JSON per the schema in the system prompt."
    )
    return "\n".join(sections)
