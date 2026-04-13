import json

from router_config import TASK_CONFIG


def build_router_system_prompt() -> str:
    allowed_task_types = list(TASK_CONFIG.keys())

    return f"""
Ты — routing model.
Твоя задача — определить только task_type запроса пользователя.

Разрешенные task_type:
{json.dumps(allowed_task_types, ensure_ascii=False)}

Верни строго JSON такого вида:
{{
  "task_type": "..."
}}

Правила:
1. Верни только JSON.
2. Не добавляй пояснений.
3. Не добавляй markdown.
4. Выбирай только из разрешенных task_type.
""".strip()


def build_router_user_prompt(message: str, attachments: list[dict]) -> str:
    return json.dumps(
        {
            "message": message,
            "attachments": attachments,
        },
        ensure_ascii=False,
        indent=2,
    )