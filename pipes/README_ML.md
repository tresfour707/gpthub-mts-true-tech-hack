# ML Router

## Что делает
ML Router получает запрос пользователя и возвращает routing decision:
- task_type
- selected_model
- tools
- fallback_model
- mode

## Логика
1. Если случай очевидный, используется rule-based routing:
   - image -> image_understanding
   - file -> file_qa
   - audio -> audio_transcription / audio_understanding
   - image-generation keywords -> image_generation

2. Если случай неочевидный, используется LLM-router:
   - routing model возвращает только task_type
   - итоговый JSON собирается кодом по TASK_CONFIG

## Вход
```python
{
    "message": "Найди свежие новости про OpenAI",
    "attachments": []
}