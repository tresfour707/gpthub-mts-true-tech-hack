import json
import os
import re

import requests

from llm_router_prompt import build_router_system_prompt, build_router_user_prompt
from router_config import TASK_CONFIG


MWS_API_URL = "https://api.gpt.mws.ru/v1/chat/completions"
ROUTER_MODEL = "qwen3-32b"
ROUTER_FALLBACK_MODEL = "gemma-3-27b-it"


def _extract_json_object(text: str) -> dict:
    if text is None:
        raise ValueError("Router returned None content")

    text = text.strip()
    text = re.sub(r"^```json\s*", "", text)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group(0))

    raise ValueError(f"Could not extract JSON from router output: {text}")


def _validate_task_type(task_type: str) -> str:
    if task_type not in TASK_CONFIG:
        raise ValueError(f"Unsupported task_type from router: {task_type}")
    return task_type


def _call_router_model(model: str, message: str, attachments: list[dict]) -> str:
    api_key = os.getenv("MWS_API_KEY")
    if not api_key:
        raise RuntimeError("MWS_API_KEY is not set")

    payload = {
        "model": model,
        "temperature": 0,
        "max_tokens": 200,
        "messages": [
            {
                "role": "system",
                "content": build_router_system_prompt(),
            },
            {
                "role": "user",
                "content": build_router_user_prompt(message, attachments),
            },
        ],
    }

    response = requests.post(
        MWS_API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )
    response.raise_for_status()

    data = response.json()
    content = data["choices"][0]["message"]["content"]

    print("ROUTER TASK TYPE RAW CONTENT:")
    print(content)

    parsed = _extract_json_object(content)
    task_type = parsed["task_type"]

    return _validate_task_type(task_type)


def detect_llm_task_type(message: str, attachments: list[dict]) -> str:
    try:
        return _call_router_model(ROUTER_MODEL, message, attachments)
    except Exception as e:
        print(f"Router main model failed: {e}")
        return _call_router_model(ROUTER_FALLBACK_MODEL, message, attachments)