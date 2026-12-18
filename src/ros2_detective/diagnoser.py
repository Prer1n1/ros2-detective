"""Call Claude with the assembled prompt and parse its JSON response into a Diagnosis."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass

from ros2_detective import prompt


@dataclass
class Diagnosis:
    root_cause: str
    why: str
    fix_command: str
    confidence: float


class DiagnoserError(RuntimeError):
    """The LLM call failed, the API key is missing, or the response was unparseable."""


DEFAULT_MODEL = "claude-opus-5-5"


def diagnose(
    context: dict,
    user_question: str | None = None,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 2048,
) -> Diagnosis:
    """Run the full pipeline: build prompt -> call Claude -> parse JSON -> Diagnosis."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise DiagnoserError(
            "ANTHROPIC_API_KEY is not set. Get a key at https://console.anthropic.com/ "
            "and then run: export ANTHROPIC_API_KEY=sk-..."
        )

    try:
        import anthropic
    except ImportError as exc:
        raise DiagnoserError(
            "anthropic package not installed. Run: pip install anthropic>=0.40.0"
        ) from exc

    client = anthropic.Anthropic()
    user_prompt = prompt.build_prompt(context, user_question)

    try:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=prompt.SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_prompt},
                # Prefill forces the model to continue valid JSON from the first token.
                {"role": "assistant", "content": "{"},
            ],
        )
    except anthropic.APIError as exc:
        raise DiagnoserError(f"Claude API call failed: {exc}") from exc

    raw = "{" + response.content[0].text
    return _parse_response(raw)


def _parse_response(raw: str) -> Diagnosis:
    """Parse a JSON response from Claude into a Diagnosis, stripping anything after the JSON object."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        # Claude sometimes appends prose after the JSON despite the system prompt;
        # try to extract just the first balanced object.
        end = _find_json_object_end(raw)
        if end is None:
            raise DiagnoserError(f"LLM returned unparseable response:\n{raw[:1000]}")
        try:
            data = json.loads(raw[:end])
        except json.JSONDecodeError as exc:
            raise DiagnoserError(f"LLM returned unparseable response: {exc}\n{raw[:1000]}") from exc

    try:
        confidence = float(data.get("confidence", 0.0))
    except (TypeError, ValueError):
        confidence = 0.0

    return Diagnosis(
        root_cause=str(data.get("root_cause", "")).strip(),
        why=str(data.get("why", "")).strip(),
        fix_command=str(data.get("fix_command", "")).strip(),
        confidence=max(0.0, min(1.0, confidence)),
    )


def _find_json_object_end(text: str) -> int | None:
    """Return the index just past the closing brace of the first complete JSON object in text."""
    depth = 0
    in_string = False
    escape = False
    for i, ch in enumerate(text):
        if escape:
            escape = False
            continue
        if ch == "\\" and in_string:
            escape = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i + 1
    return None
