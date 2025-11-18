import argparse
import json
from pathlib import Path

from src.orchestration.workflow import build_scroll_stopper
from src.models.schema import ScrollStopperRequest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generador de videos scroll-stopper")
    parser.add_argument("--product_name", required=True)
    parser.add_argument("--offer", required=True)
    parser.add_argument("--niche", required=True)
    parser.add_argument("--target_audience", required=True)
    parser.add_argument("--platform", choices=["tiktok", "instagram_reels", "youtube_shorts"], required=True)
    parser.add_argument("--duration_seconds", type=int, default=25)
    parser.add_argument("--aspect_ratio", choices=["9:16", "1:1", "16:9"], default="9:16")
    parser.add_argument("--language", choices=["es", "en"], default="es")
    parser.add_argument("--disable_midjourney", action="store_true")
    parser.add_argument("--disable_openai_images", action="store_true")
    parser.add_argument("--disable_kling", action="store_true")
    parser.add_argument("--disable_subtitles", action="store_true")
    parser.add_argument("--export_storyboard", action="store_true")
    parser.add_argument("--storyboard_path", default="V1/assets/final/storyboard.json")
    return parser.parse_args()


def main():
    args = parse_args()
    request = ScrollStopperRequest(
        product_name=args.product_name,
        offer=args.offer,
        niche=args.niche,
        target_audience=args.target_audience,
        platform=args.platform,
        duration_seconds=args.duration_seconds,
        aspect_ratio=args.aspect_ratio,
        language=args.language,
        use_midjourney=not args.disable_midjourney,
        use_openai_images=not args.disable_openai_images,
        use_kling=not args.disable_kling,
        generate_subtitles=not args.disable_subtitles,
    )

    result = build_scroll_stopper(request)
    print(f"Video final generado en: {result.video_path}")

    if args.export_storyboard:
        path = Path(args.storyboard_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps([scene.dict() for scene in result.storyboard], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Storyboard exportado en: {path}")


if __name__ == "__main__":
    main()
