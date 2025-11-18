from functools import lru_cache
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseSettings, Field, validator


ROOT_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT_DIR / ".env"

if ENV_PATH.exists():
    load_dotenv(ENV_PATH)


class Settings(BaseSettings):
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    wavespeed_api_key: Optional[str] = Field(None, env="WAVESPEED_API_KEY")
    kling_api_token: Optional[str] = Field(None, env="Kling_API_TOKEN")
    elevenlabs_api_key: str = Field(..., env="ELEVENLABS_API_KEY")
    elevenlabs_default_voice_id: str = Field(..., env="ELEVENLABS_DEFAULT_VOICE_ID")
    musicgen_model_name: str = Field("facebook/musicgen-large", env="MUSICGEN_MODEL_NAME")
    ffmpeg_binary: Optional[str] = Field(None, env="FFMPEG_BINARY")

    class Config:
        env_file = ENV_PATH
        env_file_encoding = "utf-8"

    @validator("ffmpeg_binary")
    def ensure_ffmpeg_in_path(cls, value: Optional[str]) -> Optional[str]:
        if value and not Path(value).exists():
            raise ValueError("FFMPEG_BINARY path does not exist")
        return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


__all__ = ["Settings", "get_settings", "ROOT_DIR"]
