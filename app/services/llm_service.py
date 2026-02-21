import requests
import json
from app.config import (
    OLLAMA_BASE_URL,   # <-- change from BASE_URL
    LLM_MODEL,
    TEMPERATURE,
    TOP_P,
    REPEAT_PENALTY,
    NUM_CTX,
    API_KEY
)

def stream_response(prompt: str):

    headers = {
        "x-api-key": API_KEY
    }

    payload = {
        "model": LLM_MODEL,
        "prompt": prompt,
        "stream": True,
        "options": {
            "temperature": TEMPERATURE,
            "top_p": TOP_P,
            "repeat_penalty": REPEAT_PENALTY,
            "num_ctx": NUM_CTX,
            "num_predict": 1024
        }
    }

    with requests.post(
        OLLAMA_BASE_URL,   # ✅ call proxy, not ollama directly
        json=payload,
        headers=headers,
        stream=True,
        timeout=120
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines():
            if line:
                try:
                    yield line.decode("utf-8")
                except Exception:
                    continue