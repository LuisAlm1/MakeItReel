from typing import List, Tuple

import requests

from src.config import get_settings, ROOT_DIR
from src.models.schema import Scene, ScrollStopperRequest


CHAT_MODEL = "gpt-4.1"
IMAGE_MODEL = "gpt-image-1"


def _aspect_ratio_to_size(aspect_ratio: str) -> str:
    mapping = {
        "9:16": "1024x1792",
        "16:9": "1792x1024",
        "1:1": "1024x1024",
    }
    return mapping.get(aspect_ratio, "1024x1792")


def generate_script_and_storyboard(req: ScrollStopperRequest) -> Tuple[str, List[Scene]]:
    settings = get_settings()
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }

    system_prompt = (
        "Eres un creativo publicitario experto en videos cortos de alto impacto. "
        "Genera un guion y storyboard en español o inglés según se solicite. "
        "Entrega el guion como bloques numerados y un storyboard conciso."
    )

    user_prompt = f"""
Brief del producto:
- Producto: {req.product_name}
- Oferta: {req.offer}
- Nicho: {req.niche}
- Audiencia objetivo: {req.target_audience}
- Plataforma: {req.platform}
- Duración aproximada: {req.duration_seconds} segundos
- Idioma: {req.language}
- Relación de aspecto: {req.aspect_ratio}

Devuelve:
1) Guion completo para voz en off.
2) Storyboard con escenas numeradas. Para cada escena incluye:\n- Descripción visual\n- Texto en pantalla breve\n- Duración sugerida en segundos\n- Prompt de imagen detallado.\n"""

    payload = {
        "model": CHAT_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    response = requests.post(
        "https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=60
    )
    response.raise_for_status()
    data = response.json()
    content = data["choices"][0]["message"]["content"]

    script_lines: List[str] = []
    scenes: List[Scene] = []

    for line in content.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped[0].isdigit() and "." in stripped:
            script_lines.append(stripped)
        elif stripped.lower().startswith("escena") or stripped.startswith("-"):
            continue
        else:
            # Simple heuristic to build scenes
            scenes.append(
                Scene(
                    index=len(scenes),
                    description=stripped,
                    on_screen_text=stripped[:60],
                    suggested_duration=max(req.duration_seconds / max(1, req.duration_seconds // 5), 3),
                    image_prompt=f"High-impact ad visual for {req.product_name}: {stripped}",
                )
            )

    if not scenes:
        scenes.append(
            Scene(
                index=0,
                description="Producto destacado con llamada a la acción clara",
                on_screen_text=req.offer,
                suggested_duration=req.duration_seconds,
                image_prompt=f"Dynamic ad featuring {req.product_name} with offer {req.offer}",
            )
        )

    script_text = "\n".join(script_lines) if script_lines else content
    return script_text, scenes


def generate_image_with_openai(prompt: str, aspect_ratio: str) -> str:
    settings = get_settings()
    size = _aspect_ratio_to_size(aspect_ratio)
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": IMAGE_MODEL,
        "prompt": prompt,
        "size": size,
        "n": 1,
        "response_format": "url",
    }

    response = requests.post("https://api.openai.com/v1/images", headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    data = response.json()
    image_url = data.get("data", [{}])[0].get("url")
    if not image_url:
        raise ValueError("No image URL returned by OpenAI")

    output_dir = ROOT_DIR / "V1" / "assets" / "temp" / "images"
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / f"openai_image_{abs(hash(prompt))}.png"

    image_resp = requests.get(image_url, timeout=60)
    image_resp.raise_for_status()
    file_path.write_bytes(image_resp.content)
    return str(file_path)


__all__ = [
    "generate_script_and_storyboard",
    "generate_image_with_openai",
]
