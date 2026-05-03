import json
import os
import re

import requests


from planner_llm_prompt import build_planner_system_prompt, build_planner_user_prompt
from router_config import TASK_CONFIG


MWS_API_URL = "https://api.gpt.mws.ru/v1/chat/completions"
PLANNER_MODEL = "qwen3-32b"
PLANNER_FALLBACK_MODEL = "gemma-3-27b-it"


def _extract_json_object(text: str) -> dict:
    if text is None:
        raise ValueError("Planner returned None content")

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

    raise ValueError(f"Could not extract JSON from planner output: {text}")


def _validate_planner_output(data: dict, task_types: list[str]) -> dict:
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        raise ValueError("Planner must return non-empty steps list")

    for step in steps:
        if "step_id" not in step:
            raise ValueError("Planner step has no step_id")
        if "task_type" not in step:
            raise ValueError("Planner step has no task_type")
        if "prompt" not in step:
            raise ValueError("Planner step has no prompt")
        if "output_key" not in step:
            raise ValueError("Planner step has no output_key")

        if step["task_type"] not in task_types:
            raise ValueError(f"Planner returned unexpected task_type: {step['task_type']}")

    return {"steps": steps}


def _call_planner_model(model: str, message: str, task_types: list[str]) -> dict:
    api_key = os.getenv("MWS_API_KEY")
    if not api_key:
        raise RuntimeError("MWS_API_KEY is not set")

    payload = {
        "model": model,
        "temperature": 0,
        "max_tokens": 500,
        "messages": [
            {
                "role": "system",
                "content": build_planner_system_prompt(),
            },
            {
                "role": "user",
                "content": build_planner_user_prompt(message, task_types),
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

    print("PLANNER RAW CONTENT:")
    print(content)

    parsed = _extract_json_object(content)
    return _validate_planner_output(parsed, task_types)


def build_composition_plan(message: str, task_types: list[str]) -> dict:
    try:
        return _call_planner_model(PLANNER_MODEL, message, task_types)
    except Exception as e:
        print(f"Planner main model failed: {e}")
        return _call_planner_model(PLANNER_FALLBACK_MODEL, message, task_types)