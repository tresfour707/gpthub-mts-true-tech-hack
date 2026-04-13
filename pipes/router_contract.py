INPUT_EXAMPLE = {
    "message": "Что в этом PDF?",
    "attachments": [
        {"type": "file"}
    ]
}

OUTPUT_EXAMPLE = {
    "task_type": "file_qa",
    "selected_model": "qwen2.5-72b-instruct",
    "tools": ["file_parser", "retrieval"],
    "fallback_model": "qwen3-32b",
    "mode": "auto",
}