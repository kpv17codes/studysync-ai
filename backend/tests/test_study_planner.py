
import json
from unittest.mock import MagicMock
from urllib.error import URLError

import pytest

from app.study_planner import generate_study_plan


def mock_response(monkeypatch, payload):
    response = MagicMock()
    response.read.return_value = json.dumps(payload).encode()

    connection = MagicMock()
    connection.__enter__.return_value = response

    monkeypatch.setattr(
        "app.study_planner.urlopen",
        lambda request, timeout: connection,
    )


def test_valid_ai_response(monkeypatch):
    mock_response(
        monkeypatch,
        {
            "done_reason": "stop",
            "response": "[2, 1, 3]",
        },
    )

    assert generate_study_plan("Rank tasks", 3) == [2, 1, 3]


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {"done_reason": "length", "response": "[1, 2, 3]"},
        {"done_reason": "stop"},
        {"done_reason": "stop", "response": [1, 2, 3]},
        {"done_reason": "stop", "response": "invalid JSON"},
        {"done_reason": "stop", "response": "{}"},
        {"done_reason": "stop", "response": "[1, 1, 3]"},
        {"done_reason": "stop", "response": "[1, 2]"},
        {"done_reason": "stop", "response": "[1, 2, 4]"},
        {"done_reason": "stop", "response": "[true, 2, 3]"},
        {"done_reason": "stop", "response": "[1.0, 2, 3]"},
    ],
    ids=[
        "invalid_outer_response",
        "incomplete_generation",
        "missing_response",
        "incorrect_response_type",
        "invalid_json",
        "not_an_array",
        "duplicate_task",
        "missing_task",
        "out_of_range_task",
        "boolean_task_number",
        "decimal_task_number",
    ],
)
def test_invalid_ai_response(monkeypatch, payload):
    mock_response(monkeypatch, payload)

    assert generate_study_plan("Rank tasks", 3) is None


def test_ai_connection_failure(monkeypatch):
    def unavailable(request, timeout):
        raise URLError("Ollama unavailable")

    monkeypatch.setattr(
        "app.study_planner.urlopen",
        unavailable,
    )

    assert generate_study_plan("Rank tasks", 3) is None


def test_ai_timeout(monkeypatch):
    def timeout_error(request, timeout):
        assert timeout == 8
        raise TimeoutError("AI request timed out")

    monkeypatch.setattr(
        "app.study_planner.urlopen",
        timeout_error,
    )

    assert generate_study_plan("Rank tasks", 3) is None
