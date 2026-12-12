from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    vezilka_api_key: str = ""
    vezilka_base_url: str = "https://litellm.vezilka.ai/v1"
    vezilka_chat_model: str = "qwen4-1"
    vezilka_embedding_model: str = ""
    embedding_dimensions: int | None = None
    vezilka_ocr_model: str = ""
    vezilka_json_mode: bool = False
    ai_rate_limit_per_min: int = 20
    dataset_dir: str = "data/processed"
    storage_bucket: str = "presentations"
    min_text_chars: int = 200

    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    frontend_url: str = "http://localhost:5173"

    max_upload_bytes: int = 10 * 1024 * 1024
    min_questions: int = 3
    max_questions: int = 20


@lru_cache
def get_settings() -> Settings:
    return Settings()
