
import json
from unittest.mock import MagicMock, patch
from urllib.error import URLError

import pytest

from app.study_planner import generate_study_plan


@pytest.fixture(autouse=True)
def configure_groq(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")


def mock_response(content, finish_reason="stop"):
    response = MagicMock()
    response.__enter__.return_value.read.return_value = (
        json.dumps({
            "choices": [{
                "finish_reason": finish_reason,
                "message": {"content": content},
            }]
        }).encode()
    )
    return response


@patch("app.study_planner.urlopen")
def test_valid_groq_response(mock_urlopen):
    mock_urlopen.return_value = mock_response(
        '{"order": [2, 1, 3]}'
    )
    assert generate_study_plan("Rank tasks", 3) == [2, 1, 3]


@pytest.mark.parametrize("content", [
    '{"order": [1, 1, 3]}',
    '{"order": [1, 2]}',
    '{"order": [1, 2, 4]}',
    '{"order": [true, 2, 3]}',
    '{"order": [1.0, 2, 3]}',
    '{"order": "invalid"}',
    '{"unexpected": [1, 2, 3]}',
    "invalid JSON",
])
@patch("app.study_planner.urlopen")
def test_invalid_groq_response(mock_urlopen, content):
    mock_urlopen.return_value = mock_response(content)
    assert generate_study_plan("Rank tasks", 3) is None


@patch("app.study_planner.urlopen")
def test_groq_truncated_response(mock_urlopen):
    mock_urlopen.return_value = mock_response(
        '{"order": [1, 2, 3]}', "length"
    )
    assert generate_study_plan("Rank tasks", 3) is None


@patch("app.study_planner.urlopen")
def test_groq_connection_failure(mock_urlopen):
    mock_urlopen.side_effect = URLError("Unavailable")
    assert generate_study_plan("Rank tasks", 3) is None


@patch("app.study_planner.urlopen")
def test_groq_timeout(mock_urlopen):
    mock_urlopen.side_effect = TimeoutError()
    assert generate_study_plan("Rank tasks", 3) is None


@patch("app.study_planner.urlopen")
def test_groq_missing_key(mock_urlopen, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY")
    assert generate_study_plan("Rank tasks", 3) is None
    mock_urlopen.assert_not_called()
