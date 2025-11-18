from pathlib import Path
from typing import List

from src.models.schema import Scene


def export_srt(scenes: List[Scene], output_path: str) -> str:
    current_time = 0.0
    lines = []
    for idx, scene in enumerate(scenes, start=1):
        start = _format_timestamp(current_time)
        end = _format_timestamp(current_time + scene.suggested_duration)
        lines.append(str(idx))
        lines.append(f"{start} --> {end}")
        lines.append(scene.on_screen_text)
        lines.append("")
        current_time += scene.suggested_duration

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(lines), encoding="utf-8")
    return str(output_file)


def _format_timestamp(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hrs:02}:{mins:02}:{secs:02},{millis:03}"


__all__ = ["export_srt"]
