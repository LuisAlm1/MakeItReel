import base64
import time
from pathlib import Path
from typing import Optional

import requests

from src.config import get_settings, ROOT_DIR


API_URL = "https://api.wavespeed.ai/v1/inference/midjourney/text-to-image"


def generate_image_with_midjourney(prompt: str, aspect_ratio: str) -> str:
    settings = get_settings()
    if not settings.wavespeed_api_key:
        raise ValueError("WAVESPEED_API_KEY is required to call Midjourney via WaveSpeed")

    payload = {
        "prompt": prompt,
        "negative_prompt": "",
        "aspect_ratio": aspect_ratio,
        "quality": 1,
        "seed": -1,
        "enable_base64_output": True,
    }

    headers = {
        "Authorization": f"Bearer {settings.wavespeed_api_key}",
        "Content-Type": "application/json",
    }

    response = requests.post(API_URL, headers=headers, json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()

    image_data: Optional[str] = None
    if data.get("data"):
        image_data = data["data"][0].get("base64") or data["data"][0].get("url")

    if not image_data:
        raise ValueError("Midjourney response did not include image data")

    output_dir = ROOT_DIR / "V1" / "assets" / "temp" / "images"
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / f"midjourney_{abs(hash(prompt))}.png"

    if image_data.startswith("http"):
        img_resp = requests.get(image_data, timeout=60)
        img_resp.raise_for_status()
        file_path.write_bytes(img_resp.content)
    else:
        file_path.write_bytes(base64.b64decode(image_data))

    return str(file_path)


__all__ = ["generate_image_with_midjourney"]
