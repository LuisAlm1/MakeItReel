from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class Scene(BaseModel):
    index: int
    description: str
    on_screen_text: str
    suggested_duration: float = Field(..., description="Duration in seconds")
    image_prompt: str


class SceneAssets(BaseModel):
    scene_index: int
    image_path: Optional[str] = None
    video_clip_path: Optional[str] = None


class ScrollStopperRequest(BaseModel):
    product_name: str
    offer: str
    niche: str
    target_audience: str
    platform: Literal["tiktok", "instagram_reels", "youtube_shorts"]
    duration_seconds: int = 25
    aspect_ratio: Literal["9:16", "1:1", "16:9"] = "9:16"
    language: Literal["es", "en"] = "es"
    use_midjourney: bool = True
    use_openai_images: bool = True
    use_kling: bool = True
    generate_subtitles: bool = True


class ScrollStopperResult(BaseModel):
    video_path: str
    storyboard: List[Scene]
    script_text: str
    voice_path: str
    music_path: str
    scene_assets: List[SceneAssets]


__all__ = [
    "Scene",
    "SceneAssets",
    "ScrollStopperRequest",
    "ScrollStopperResult",
]
