
import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://host.docker.internal:11434",
)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")


def generate_study_plan(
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

    try:
        with urlopen(request, timeout=8) as response:
            result = json.loads(response.read())

        if not isinstance(result, dict):
            return None

        if result.get("done_reason") != "stop":
            return None

        raw_order = result.get("response")

        if not isinstance(raw_order, str):
            return None

        order = json.loads(raw_order)

        if not isinstance(order, list):
            return None

        if not all(type(number) is int for number in order):
            return None

        if sorted(order) != list(range(1, task_count + 1)):
            return None

        return order

    except (URLError, OSError, ValueError):
        return None
