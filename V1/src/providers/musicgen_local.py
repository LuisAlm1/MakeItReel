from pathlib import Path

from transformers import pipeline

from src.config import get_settings


_synthesizer = None


def _get_pipeline():
    global _synthesizer
    if _synthesizer is None:
        settings = get_settings()
        _synthesizer = pipeline("text-to-audio", settings.musicgen_model_name)
    return _synthesizer


def generate_music(description: str, duration_seconds: int, output_path: str) -> str:
    synthesizer = _get_pipeline()
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    result = synthesizer(
        description,
        forward_params={"do_sample": True, "max_new_tokens": duration_seconds * 20},
    )

    # Save the waveform to disk
    audio = result["audio"]
    sampling_rate = result["sampling_rate"]

    try:
        from scipy.io.wavfile import write

        write(output_file, sampling_rate, audio)
    except Exception as exc:  # pragma: no cover - safeguards optional dependency
        raise RuntimeError(f"Failed to write audio file: {exc}") from exc

    return str(output_file)


__all__ = ["generate_music"]
