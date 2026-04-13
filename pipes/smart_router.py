from llm_router import detect_llm_task_type
from router_config import TASK_CONFIG


def build_routing_json(task_type: str) -> dict:
    config = TASK_CONFIG[task_type]

    return {
        "task_type": task_type,
        "selected_model": config["selected_model"],
        "tools": config["tools"],
        "fallback_model": config["fallback_model"],
        "mode": "auto",
    }


def route_user_input(user_input: dict) -> dict:
    message = (user_input.get("message") or "").strip()
    attachments = user_input.get("attachments", [])

    task_type = detect_llm_task_type(message, attachments)

    return build_routing_json(task_type)