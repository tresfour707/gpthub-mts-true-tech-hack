from planner_llm import build_composition_plan
from router_config import TASK_CONFIG
from router_llm import detect_routing_mode_and_types


def _build_single_json(task_type: str, message: str) -> dict:
    config = TASK_CONFIG[task_type]

    return {
        "routing_mode": "single",
        "steps": [
            {
                "step_id": 1,
                "task_type": task_type,
                "selected_model": config["selected_model"],
                "tools": config["tools"],
                "fallback_model": config["fallback_model"],
                "prompt": message,
                "output_key": "final_answer",
                "mode": "auto",
            }
        ],
    }


def _build_composition_json(steps: list[dict]) -> dict:
    final_steps = []

    for step in steps:
        task_type = step["task_type"]
        config = TASK_CONFIG[task_type]

        final_step = {
            "step_id": step["step_id"],
            "task_type": task_type,
            "selected_model": config["selected_model"],
            "tools": config["tools"],
            "fallback_model": config["fallback_model"],
            "prompt": step["prompt"],
            "output_key": step["output_key"],
            "mode": "auto",
        }

        if "input_from" in step:
            final_step["input_from"] = step["input_from"]

        final_steps.append(final_step)

    return {
        "routing_mode": "composition",
        "steps": final_steps,
    }


def route_user_input(user_input: dict) -> dict:
    message = (user_input.get("message") or "").strip()
    attachments = user_input.get("attachments", [])

    router_output = detect_routing_mode_and_types(message, attachments)

    if router_output["routing_mode"] == "single":
        return _build_single_json(router_output["task_type"], message)

    planner_output = build_composition_plan(message, router_output["task_types"])
    return _build_composition_json(planner_output["steps"])