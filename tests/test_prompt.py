"""Tests for prompt.build_prompt — verifies context and hints are embedded faithfully."""
from __future__ import annotations

from ros2_detective.prompt import SYSTEM_PROMPT, build_prompt


SAMPLE_CONTEXT: dict = {
    "schema_version": 1,
    "tf_tree": [
        {
            "parent": "world",
            "child": "robot",
            "publish_rate_hz": 10.0,
            "publisher_node": "/sim",
            "most_recent_transform_sec": 0.0,
            "buffer_length_sec": 0.0,
        }
    ],
    "node_graph": [],
    "qos": [],
    "params": {"/talker": {"use_sim_time": False}},
    "logs": [],
}


def test_build_prompt_embeds_context_json() -> None:
    result = build_prompt(SAMPLE_CONTEXT)
    assert '"publisher_node": "/sim"' in result
    assert '"use_sim_time": false' in result
    assert "```json" in result


def test_build_prompt_includes_user_question_when_given() -> None:
    result = build_prompt(SAMPLE_CONTEXT, user_question="my /odom is not updating")
    assert "my /odom is not updating" in result


def test_build_prompt_omits_question_section_when_none() -> None:
    result = build_prompt(SAMPLE_CONTEXT, user_question=None)
    assert "Operator's description" not in result


def test_system_prompt_names_json_output_schema() -> None:
    # The LLM is expected to return exactly these keys; the system prompt must say so.
    for key in ("root_cause", "why", "fix_command", "confidence"):
        assert key in SYSTEM_PROMPT
