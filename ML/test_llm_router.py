import json

from smart_router import route_user_input

examples = [
    {
        "message": "Напиши сказку про лиса и сделай для нее иллюстрации",
        "attachments": [],
    },
    {
        "message": "Собери свежие новости про Anthropic и напиши по ним короткий пост для телеграма",
        "attachments": [],
    },
    {
        "message": "Придумай описание нового энергетика и создай для него рекламную иллюстрацию",
        "attachments": [],
    },
    {
        "message": "Найди свежую информацию про Tesla и сделай краткий пост для соцсетей",
        "attachments": [],
    },
    {
        "message": "Придумай сказочного персонажа и сделай его визуальный образ",
        "attachments": [],
    },
    {
        "message": "Собери, что нового произошло вокруг ChatGPT, и сделай краткую выжимку для канала",
        "attachments": [],
    },
]

for i, example in enumerate(examples, start=1):
    print(f"TEST {i}")
    result = route_user_input(example)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("-" * 60)