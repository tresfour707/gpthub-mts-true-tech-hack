import json
import os
import re

import requests

from router_llm_prompt import build_router_system_prompt, build_router_user_prompt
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


def _validate_router_output(data: dict) -> dict:
    routing_mode = data.get("routing_mode")
    if routing_mode not in {"single", "composition"}:
        raise ValueError(f"Unsupported routing_mode: {routing_mode}")

    if routing_mode == "single":
        task_type = data.get("task_type")
        if task_type not in TASK_CONFIG:
            raise ValueError(f"Unsupported task_type: {task_type}")
        return {
            "routing_mode": "single",
            "task_type": task_type,
        }

    task_types = data.get("task_types")
    if not isinstance(task_types, list) or not task_types:
        raise ValueError("Composition mode requires non-empty task_types list")

    for task_type in task_types:
        if task_type not in TASK_CONFIG:
            raise ValueError(f"Unsupported task_type in composition: {task_type}")

    return {
        "routing_mode": "composition",
        "task_types": task_types,
    }


def _call_router_model(model: str, message: str, attachments: list[dict]) -> dict:
    api_key = os.getenv("MWS_API_KEY")
    if not api_key:
        raise RuntimeError("MWS_API_KEY is not set")

    payload = {
        "model": model,
        "temperature": 0,
        "max_tokens": 250,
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

    print("ROUTER RAW CONTENT:")
    print(content)

    parsed = _extract_json_object(content)
    return _validate_router_output(parsed)


def detect_routing_mode_and_types(message: str, attachments: list[dict]) -> dict:
    try:
        return _call_router_model(ROUTER_MODEL, message, attachments)
    except Exception as e:
        print(f"Router main model failed: {e}")
        return _call_router_model(ROUTER_FALLBACK_MODEL, message, attachments)