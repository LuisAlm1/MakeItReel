
# Copilot Instructions for MakeItReel

## Propósito
Generar videos tipo Reels/TikTok/Shorts de forma casi automática usando APIs de IA (OpenAI, Midjourney/WaveSpeed, Kling, ElevenLabs, MusicGen, FFmpeg/moviepy).

## Arquitectura y Estructura
**Lenguaje principal:** Python 3.10+

```
project_root/
	src/
		config.py                # Configuración y variables de entorno
		main.py                  # CLI principal
		orchestration/workflow.py# build_scroll_stopper(request)
		providers/               # Wrappers de APIs externas
		video/                   # Edición y subtítulos
		models/schema.py         # Pydantic models
	assets/
		input_images/
		temp/images/
		temp/videos/
		temp/audio/
	.env.example
	requirements.txt
	README.md
```

## Flujos críticos
- **build_scroll_stopper(request: ScrollStopperRequest) -> ScrollStopperResult**
	- Orquesta todo el proceso: guion/storyboard → imágenes → clips → voz → música → edición final.
- **main.py**: CLI que recibe parámetros y ejecuta el flujo principal.

## Convenciones y patrones
- Usar Pydantic para modelos de entrada/salida (`ScrollStopperRequest`, `ScrollStopperResult`, `Scene`, `SceneAssets`).
- Configuración vía `.env` y `config.py` (usar python-dotenv).
- Wrappers para cada API en `providers/` con manejo de errores y reintentos.
- Guardar archivos temporales en `assets/temp/` y finales en `assets/final/`.
- Crear carpetas si no existen.

## Integraciones y dependencias
- **OpenAI**: guion/storyboard/imágenes (API key en `.env`).
- **WaveSpeed/Midjourney**: imágenes potentes (API key en `.env`).
- **Kling (Imagine/Vyro)**: image-to-video (API token en `.env`).
- **ElevenLabs**: voz en off (API key y voice_id en `.env`).
- **MusicGen local**: música generativa (modelo local, requiere torch/transformers).
- **FFmpeg/moviepy**: edición de video/audio.

## Ejemplo de uso CLI
```bash
python -m src.main \
	--product_name "Servicio de consultoría" \
	--offer "50% descuento primer mes" \
	--niche "marketing digital" \
	--target_audience "dueños de pymes" \
	--platform "instagram_reels" \
	--duration_seconds 25 \
	--aspect_ratio "9:16"
```

## Requisitos mínimos en requirements.txt
- python-dotenv
- pydantic
- requests
- moviepy
- transformers
- scipy
- torch

## Buenas prácticas
- Validar claves críticas al iniciar.
- Manejar errores y reintentos en APIs.
- Limpiar archivos temporales si es necesario.
- Documentar nuevos componentes y flujos aquí conforme crezca el proyecto.

---
**Actualiza este archivo con cada cambio relevante en la arquitectura o flujos.**
