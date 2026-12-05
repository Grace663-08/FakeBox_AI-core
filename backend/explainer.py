from __future__ import annotations

import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

OLLAMA_URL = os.getenv("FAKEBOX_OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
OLLAMA_MODEL = os.getenv("FAKEBOX_OLLAMA_MODEL", "qwen3.5:4b")


def explain(result: dict, file_info: dict) -> dict:
    """Explain structured evidence locally; the media bytes are never sent to Ollama."""
    system = (
        "Explain this automated media-provenance assessment in 2-4 plain-language sentences. "
        "Never claim certainty, authorship, authenticity, or legal proof. State the media type, score, and limitation. "
        "The scope describes what the detector can inspect; it is not evidence by itself. "
        "If verdict is LIKELY_HUMAN_CREATED or AI probability is below 35%, say the model found a low AI-generation signal and do not claim artificial elements, manipulation, or suspicious traces. "
        "If verdict is UNCERTAIN, say it cannot make a reliable call. Only describe suspicious signals when verdict is LIKELY_AI_GENERATED."
    )
    payload = json.dumps({"model": OLLAMA_MODEL, "stream": False, "messages": [
        {"role": "system", "content": system},
        {"role": "user", "content": json.dumps({"file": file_info, "detector_result": result})},
    ]}).encode()
    request = Request(OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=120) as response:
            text = json.loads(response.read().decode()).get("message", {}).get("content", "").strip()
        if not text:
            raise ValueError("Ollama returned an empty explanation.")
        return {"status": "AVAILABLE", "model": OLLAMA_MODEL, "text": text}
    except (URLError, TimeoutError, ValueError, json.JSONDecodeError) as error:
        return {"status": "UNAVAILABLE", "model": OLLAMA_MODEL, "text": "Local explanation is unavailable. The detector result is still shown above.", "detail": str(error)}

