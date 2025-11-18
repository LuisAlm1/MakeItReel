from pathlib import Path

import requests

from src.config import get_settings, ROOT_DIR


MODEL_BY_LANGUAGE = {
    "es": "eleven_multilingual_v2",
    "en": "eleven_multilingual_v2",
}


def synthesize_voice(script_text: str, language: str, output_path: str) -> str:
    settings = get_settings()
    model_id = MODEL_BY_LANGUAGE.get(language, "eleven_multilingual_v2")
    headers = {
        "xi-api-key": settings.elevenlabs_api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }

    payload = {
        "text": script_text,
        "model_id": model_id,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.8},
    }

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    resp = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{settings.elevenlabs_default_voice_id}",
        headers=headers,
        json=payload,
        timeout=120,
    )
    resp.raise_for_status()
    output_file.write_bytes(resp.content)
    return str(output_file)


__all__ = ["synthesize_voice"]
