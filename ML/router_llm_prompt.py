import json

from router_config import TASK_CONFIG


def build_router_system_prompt() -> str:
    allowed_task_types = list(TASK_CONFIG.keys())

    return f"""
Ты — routing model.
Твоя задача — определить, можно ли решить запрос одним шагом или нужна композиция нескольких шагов.

Верни строго JSON в одном из двух форматов.

Если запрос решается одной моделью:
{{
  "routing_mode": "single",
  "task_type": "..."
}}

Если запрос требует нескольких последовательных шагов:
{{
  "routing_mode": "composition",
  "task_types": ["...", "..."]
}}

Разрешенные task_type:
{json.dumps(allowed_task_types, ensure_ascii=False)}

Как принимать решение:

1. Верни "single", если пользователь просит один результат, который естественно решается одним типом модели.
Примеры:
- "Объясни, что такое градиент" -> single / text_chat
- "Сделай краткое summary этой ссылки ..." -> single / url_summarization
- "Найди свежие новости про OpenAI" -> single / web_research
- "Сделай иллюстрацию кота" -> single / image_generation

2. Верни "composition", если запрос состоит из нескольких подзадач, которые логически должны выполняться по этапам.
Признаки composition:
- несколько результатов в одном запросе
- союз "и", который соединяет разные действия
- сначала нужно что-то найти / написать / проанализировать, а потом на основе этого сделать еще один результат
- разные типы задач в одной просьбе

Примеры composition:
- "Напиши сказку про дракона и сделай для нее иллюстрации"
  -> composition / ["text_chat", "image_generation"]

- "Собери свежие новости про OpenAI и напиши по ним короткий пост для телеграма"
  -> composition / ["web_research", "text_chat"]

- "Найди информацию про компанию и сделай по ней презентационный текст"
  -> composition / ["web_research", "text_chat"]

- "Придумай описание продукта и создай для него изображение"
  -> composition / ["text_chat", "image_generation"]

Правила:
1. Верни только JSON.
2. Не добавляй пояснений.
3. Не добавляй markdown.
4. Используй только разрешенные task_type.
5. В composition перечисляй task_types в порядке выполнения шагов.
6. Если сомневаешься между single и composition, но в запросе явно есть две разные последовательные задачи, выбирай composition.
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