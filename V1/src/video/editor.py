from pathlib import Path
from typing import List

from moviepy.editor import (
    AudioFileClip,
    CompositeAudioClip,
    CompositeVideoClip,
    ImageClip,
    VideoFileClip,
    concatenate_videoclips,
)

from src.models.schema import Scene, SceneAssets


TRANSITION_DURATION = 0.4


def _ken_burns(image_path: str, duration: float, aspect_ratio: str) -> ImageClip:
    clip = ImageClip(image_path).set_duration(duration)
    w, h = clip.size
    if aspect_ratio == "9:16":
        target_w, target_h = (h * 9 // 16, h)
    elif aspect_ratio == "16:9":
        target_w, target_h = (w, w * 9 // 16)
    else:
        target_w, target_h = (min(w, h), min(w, h))
    clip = clip.resize(height=target_h) if target_h < h else clip
    clip = clip.crop(width=target_w, height=target_h, x_center=w / 2, y_center=h / 2)
    zoomed = clip.fx(lambda c: c.resize(lambda t: 1 + 0.02 * t))
    return zoomed


def assemble_video(
    scenes: List[Scene],
    assets: List[SceneAssets],
    voice_path: str,
    music_path: str,
    aspect_ratio: str,
    output_path: str,
) -> str:
    clips = []
    for scene in scenes:
        asset = next((a for a in assets if a.scene_index == scene.index), None)
        duration = scene.suggested_duration
        if asset and asset.video_clip_path:
            clip = VideoFileClip(asset.video_clip_path).subclip(0, duration)
        elif asset and asset.image_path:
            clip = _ken_burns(asset.image_path, duration, aspect_ratio)
        else:
            raise ValueError(f"Scene {scene.index} missing visual assets")
        clips.append(clip.crossfadein(TRANSITION_DURATION))

    final_video = concatenate_videoclips(clips, method="compose", padding=-TRANSITION_DURATION)

    voice = AudioFileClip(voice_path)
    music = AudioFileClip(music_path).audio_fadein(1.0).volumex(0.2)
    combined_audio = CompositeAudioClip([music, voice.volumex(1.2)]).set_duration(final_video.duration)

    video_with_audio = final_video.set_audio(combined_audio)

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    video_with_audio.write_videofile(
        str(output_file),
        codec="libx264",
        audio_codec="aac",
        fps=30,
        threads=4,
    )

    return str(output_file)


__all__ = ["assemble_video"]
