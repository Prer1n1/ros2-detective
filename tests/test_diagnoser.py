"""Tests for diagnoser's pure parsing logic (no live API calls)."""
from __future__ import annotations

import pytest

from ros2_detective.diagnoser import (
    Diagnosis,
    DiagnoserError,
    _find_json_object_end,
    _parse_response,
)


def test_parse_clean_json_response() -> None:
    raw = (
        '{"root_cause": "QoS mismatch on /chatter",'
        ' "why": "Publisher is RELIABLE but subscriber is BEST_EFFORT.",'
        ' "fix_command": "Rebuild listener with matching QoS.",'
        ' "confidence": 0.9}'
    )
    diag = _parse_response(raw)
    assert diag == Diagnosis(
        root_cause="QoS mismatch on /chatter",
        why="Publisher is RELIABLE but subscriber is BEST_EFFORT.",
        fix_command="Rebuild listener with matching QoS.",
        confidence=0.9,
    )


def test_parse_strips_trailing_prose() -> None:
    # Claude sometimes appends prose after the JSON despite instructions.
    raw = (
        '{"root_cause": "x", "why": "y", "fix_command": "z", "confidence": 0.5}'
        "\nHope this helps!"
    )
    diag = _parse_response(raw)
    assert diag.root_cause == "x"
    assert diag.confidence == 0.5


def test_parse_clamps_confidence_to_unit_interval() -> None:
    raw = '{"root_cause": "x", "why": "y", "fix_command": "z", "confidence": 1.5}'
    assert _parse_response(raw).confidence == 1.0

    raw = '{"root_cause": "x", "why": "y", "fix_command": "z", "confidence": -0.2}'
    assert _parse_response(raw).confidence == 0.0


def test_parse_non_numeric_confidence_becomes_zero() -> None:
    raw = '{"root_cause": "x", "why": "y", "fix_command": "z", "confidence": "high"}'
    assert _parse_response(raw).confidence == 0.0


def test_parse_missing_keys_default_to_empty() -> None:
    raw = '{"root_cause": "only this field"}'
    diag = _parse_response(raw)
    assert diag.root_cause == "only this field"
    assert diag.why == ""
    assert diag.fix_command == ""
    assert diag.confidence == 0.0


def test_parse_garbage_raises_diagnoser_error() -> None:
    with pytest.raises(DiagnoserError, match="unparseable"):
        _parse_response("this is not json at all")


def test_parse_strips_leading_markdown_fence() -> None:
    # Newer Claude models often wrap JSON in ```json ... ``` despite the system prompt.
    raw = (
        "Here's my diagnosis:\n\n"
        "```json\n"
        '{"root_cause": "fenced", "why": "y", "fix_command": "z", "confidence": 0.7}\n'
        "```\n"
    )
    diag = _parse_response(raw)
    assert diag.root_cause == "fenced"
    assert diag.confidence == 0.7


def test_find_json_object_end_simple() -> None:
    assert _find_json_object_end('{"a": 1}trailing') == 8


def test_find_json_object_end_with_nested_braces_and_strings() -> None:
    # The scanner must not be confused by { inside strings or nested objects.
    text = '{"a": "has { and } inside", "b": {"nested": true}}  suffix'
    end = _find_json_object_end(text)
    assert end is not None
    assert text[:end] == '{"a": "has { and } inside", "b": {"nested": true}}'


def test_find_json_object_end_handles_escaped_quotes() -> None:
    text = r'{"a": "quote \"inside\" here"}'
    end = _find_json_object_end(text)
    assert end == len(text)


def test_find_json_object_end_unterminated_returns_none() -> None:
    assert _find_json_object_end('{"a": 1') is None
