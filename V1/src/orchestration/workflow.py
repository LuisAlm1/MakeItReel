import logging
from typing import List

from src.models.schema import SceneAssets, ScrollStopperRequest, ScrollStopperResult
from src.providers.elevenlabs_client import synthesize_voice
from src.providers.kling_client import generate_video_from_image
from src.providers.musicgen_local import generate_music
from src.providers.openai_client import generate_image_with_openai, generate_script_and_storyboard
from src.providers.wavespeed_midjourney_client import generate_image_with_midjourney
from src.video.editor import assemble_video
from src.video.subtitles import export_srt

logger = logging.getLogger(__name__)


def build_scroll_stopper(request: ScrollStopperRequest) -> ScrollStopperResult:
    # 1. Script + storyboard con OpenAI
    script_text, scenes = generate_script_and_storyboard(request)
    logger.info("Guion y storyboard generados con %s escenas", len(scenes))

    scene_assets: List[SceneAssets] = []

    # 2. Imágenes por escena
    for scene in scenes:
        img_prompt = scene.image_prompt or scene.description
        image_path = None
        if request.use_midjourney:
            image_path = generate_image_with_midjourney(img_prompt, request.aspect_ratio)
        elif request.use_openai_images:
            image_path = generate_image_with_openai(img_prompt, request.aspect_ratio)

        scene_assets.append(SceneAssets(scene_index=scene.index, image_path=image_path))

    # 3. Image->Video con Kling para algunas escenas
    if request.use_kling:
        for asset in scene_assets:
            if asset.image_path:
                should_animate = asset.scene_index in [0, 1, 2]
                if should_animate:
                    scene = next(s for s in scenes if s.index == asset.scene_index)
                    vid_prompt = f"Dynamic ad shot, camera movement, {scene.description}"
                    asset.video_clip_path = generate_video_from_image(
                        asset.image_path,
                        vid_prompt,
                        request.aspect_ratio,
                    )

    # 4. Voz en off con ElevenLabs
    voice_path = synthesize_voice(
        script_text,
        language=request.language,
        output_path="V1/assets/temp/audio/voiceover.mp3",
    )

    # 5. Música de fondo con MusicGen
    music_description = f"energetic, modern ad music for {request.platform}, no vocals"
    music_path = generate_music(
        description=music_description,
        duration_seconds=request.duration_seconds,
        output_path="V1/assets/temp/audio/music.wav",
    )

    # 6. Ensamblar video final
    output_path = "V1/assets/final/scroll_stopper.mp4"
    video_path = assemble_video(
        scenes=scenes,
        assets=scene_assets,
        voice_path=voice_path,
        music_path=music_path,
        aspect_ratio=request.aspect_ratio,
        output_path=output_path,
    )

    # 7. Subtítulos opcionales
    if request.generate_subtitles:
        export_srt(scenes, "V1/assets/final/scroll_stopper.srt")

    return ScrollStopperResult(
        video_path=video_path,
        storyboard=scenes,
        script_text=script_text,
        voice_path=voice_path,
        music_path=music_path,
        scene_assets=scene_assets,
    )


__all__ = ["build_scroll_stopper"]
