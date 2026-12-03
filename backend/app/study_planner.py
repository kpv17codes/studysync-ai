
import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://host.docker.internal:11434",
)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def validate_order(
    raw_order: str,
    task_count: int,
) -> list[int] | None:
    order = json.loads(raw_order)

    if not isinstance(order, list):
        return None

    if not all(type(number) is int for number in order):
        return None

    if sorted(order) != list(range(1, task_count + 1)):
        return None

    return order


def generate_with_ollama(
    prompt: str,
    task_count: int,
) -> list[int] | None:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "keep_alive": "30m",
        "format": {
            "type": "array",
            "minItems": task_count,
            "maxItems": task_count,
            "items": {
                "type": "integer",
                "enum": list(range(1, task_count + 1)),
            },
        },
        "options": {
            "temperature": 0,
            "num_predict": max(20, task_count * 5),
            "num_ctx": 2048,
        },
    }

    request = Request(
        f"{OLLAMA_URL}/api/generate",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )

    with urlopen(request, timeout=8) as response:
        result = json.loads(response.read())

    if not isinstance(result, dict):
        return None

    if result.get("done_reason") != "stop":
        return None

    raw_order = result.get("response")

    if not isinstance(raw_order, str):
        return None

    return validate_order(raw_order, task_count)


def generate_with_groq(
    prompt: str,
    task_count: int,
) -> list[int] | None:
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return None

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Rank the study tasks according to the "
                    "provided instructions. Return a JSON object "
                    "with one key named order containing an array "
                    "of task numbers. Include every task exactly "
                    "once. Do not include explanations."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "temperature": 0,
        "reasoning_effort": "low",
        "max_completion_tokens": 2048,
        "response_format": {"type": "json_object"},
    }

    request = Request(
        GROQ_URL,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "StudySyncAI/1.0",
            "Accept": "application/json",
        },
    )

    with urlopen(request, timeout=8) as response:
        result = json.loads(response.read())

    if not isinstance(result, dict):
        return None

    choices = result.get("choices")

    if not isinstance(choices, list) or not choices:
        return None

    choice = choices[0]

    if not isinstance(choice, dict):
        return None

    if choice.get("finish_reason") != "stop":
        return None

    message = choice.get("message")

    if not isinstance(message, dict):
        return None

    content = message.get("content")

    if not isinstance(content, str):
        return None

    parsed = json.loads(content)

    if not isinstance(parsed, dict):
        return None

    return validate_order(
        json.dumps(parsed.get("order")),
        task_count,
    )


def generate_study_plan(
    prompt: str,
    task_count: int,
) -> list[int] | None:
    provider = os.getenv("AI_PROVIDER", "ollama").lower()

    try:
        if provider == "groq":
            return generate_with_groq(prompt, task_count)

        if provider == "ollama":
            return generate_with_ollama(prompt, task_count)

        return None

    except (URLError, OSError, ValueError):
        return None
