# Scroll-Stopper Generator (V1)

Sistema orquestador para generar videos cortos tipo Reels/TikTok/Shorts usando OpenAI, Midjourney vía WaveSpeed, Kling, ElevenLabs, MusicGen local y MoviePy/FFmpeg.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r V1/requirements.txt
```

## Configuración

1. Copia `.env.example` a `.env` en el directorio `V1/` y rellena las llaves:
   ```bash
   cp V1/.env.example V1/.env
   ```
2. Variables requeridas:
   - `OPENAI_API_KEY`
   - `WAVESPEED_API_KEY`
   - `Kling_API_TOKEN`
   - `ELEVENLABS_API_KEY`
   - `ELEVENLABS_DEFAULT_VOICE_ID`
   - `MUSICGEN_MODEL_NAME` (por defecto `facebook/musicgen-large`)
   - `FFMPEG_BINARY` (opcional si ffmpeg no está en el PATH)

## Uso rápido

Ejemplo de ejecución:

```bash
python -m src.main \
  --product_name "Servicio de consultoría" \
  --offer "50% descuento primer mes" \
  --niche "marketing digital" \
  --target_audience "dueños de pymes" \
  --platform "instagram_reels" \
  --duration_seconds 25 \
  --aspect_ratio "9:16" \
  --export_storyboard
```

Esto generará un video final en `V1/assets/final/scroll_stopper.mp4` y un storyboard en JSON.

## Estructura

- `src/config.py`: carga de configuración y variables de entorno.
- `src/models/schema.py`: modelos Pydantic para requests/responses.
- `src/providers/`: wrappers de API (OpenAI, WaveSpeed/Midjourney, Kling, ElevenLabs, MusicGen local).
- `src/orchestration/workflow.py`: función principal `build_scroll_stopper`.
- `src/video/`: utilidades para ensamblado de video y subtítulos.
- `assets/`: carpetas temporales y finales.

## Notas

- MoviePy requiere ffmpeg instalado y accesible.
- MusicGen local necesita PyTorch; asegúrate de contar con aceleración adecuada.
- Las llamadas a API pueden tardar; se recomienda usar llaves válidas y ancho de banda suficiente.
