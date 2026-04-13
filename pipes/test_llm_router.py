import json

from smart_router import route_user_input

examples = [
    {
        "message": "Сделай краткое summary этой ссылки https://example.com",
        "attachments": [],
    },
    {
        "message": "Найди свежие новости про OpenAI",
        "attachments": [],
    },
    {
        "message": "Сделай иллюстрацию кота в очках",
        "attachments": [],
    },
    {
        "message": "Что изображено на этой картинке?",
        "attachments": [{"type": "image"}],
    },
    {
        "message": "Что в этом PDF?",
        "attachments": [{"type": "file"}],
    },
    {
        "message": "Расшифруй это аудио",
        "attachments": [{"type": "audio"}],
    },
]

for i, example in enumerate(examples, start=1):
    print(f"TEST {i}")

    result = route_user_input(example)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("-" * 60)