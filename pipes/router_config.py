TASK_CONFIG = {
    "text_chat": {
        "selected_model": "qwen2.5-72b-instruct",
        "tools": [],
        "fallback_model": "llama-3.3-70b-instruct",
    },
    "image_understanding": {
        "selected_model": "qwen3-vl-30b-a3b-instruct",
        "tools": [],
        "fallback_model": "qwen2.5-vl-72b",
    },
    "image_generation": {
        "selected_model": "qwen-image",
        "tools": [],
        "fallback_model": "qwen-image-lightning",
    },
    "audio_transcription": {
        "selected_model": "whisper-turbo-local",
        "tools": [],
        "fallback_model": "whisper-medium",
    },
    "audio_understanding": {
        "selected_model": "whisper-turbo-local",
        "tools": ["audio_postprocess_llm"],
        "fallback_model": "whisper-medium",
    },
    "file_qa": {
        "selected_model": "qwen2.5-72b-instruct",
        "tools": ["file_parser", "retrieval"],
        "fallback_model": "qwen3-32b",
    },
    "url_summarization": {
        "selected_model": "qwen3-32b",
        "tools": ["url_parser"],
        "fallback_model": "gemma-3-27b-it",
    },
    "web_research": {
        "selected_model": "qwen2.5-72b-instruct",
        "tools": ["web_search", "url_parser"],
        "fallback_model": "qwen3-32b",
    },
}