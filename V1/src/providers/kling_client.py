import time
from pathlib import Path
from typing import Optional

import requests

from src.config import get_settings, ROOT_DIR


CREATE_URL = "https://api.vyro.ai/v2/video/image-to-video"
STATUS_URL = "https://api.vyro.ai/v2/assets/{asset_id}/status"
STYLE = "kling-1.0-standard"


def generate_video_from_image(
    image_path: str,
    prompt: str,
    aspect_ratio: str,
    poll_interval: float = 5.0,
    timeout: float = 300.0,
) -> str:
    settings = get_settings()
    if not settings.kling_api_token:
        raise ValueError("Kling_API_TOKEN is required to generate video clips")

    with open(image_path, "rb") as f:
        files = {"image": (Path(image_path).name, f, "image/png")}
        data = {"prompt": prompt, "style": STYLE, "aspect_ratio": aspect_ratio}
        headers = {"Authorization": f"Bearer {settings.kling_api_token}"}
        resp = requests.post(CREATE_URL, headers=headers, files=files, data=data, timeout=60)
        resp.raise_for_status()
        creation = resp.json()

    asset_id = creation.get("id")
    if not asset_id:
        raise ValueError("Kling response missing asset id")

    start_time = time.time()
    status = creation.get("status", "processing")
    while status in {"processing", "queued"}:
        if time.time() - start_time > timeout:
            raise TimeoutError("Kling video generation timed out")
        time.sleep(poll_interval)
        status_resp = requests.get(
            STATUS_URL.format(asset_id=asset_id),
            headers={"Authorization": f"Bearer {settings.kling_api_token}"},
            timeout=30,
        )
        status_resp.raise_for_status()
        status_data = status_resp.json()
        status = status_data.get("status", "failed")
        if status == "succeeded":
            video_url = status_data.get("url") or status_data.get("result", {}).get("url")
            if not video_url:
                raise ValueError("Kling status missing video URL")
            output_dir = ROOT_DIR / "V1" / "assets" / "temp" / "videos"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"kling_{asset_id}.mp4"
            video_resp = requests.get(video_url, timeout=60)
            video_resp.raise_for_status()
            output_path.write_bytes(video_resp.content)
            return str(output_path)

    raise RuntimeError(f"Kling video generation failed with status: {status}")


__all__ = ["generate_video_from_image"]
