from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Pose Recreation API"
    environment: str = "local"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    database_url: str = "postgresql+psycopg2://pose:pose@localhost:5432/pose"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    s3_bucket: str = "pose-outlines"
    s3_region: str = "us-east-1"
    s3_endpoint_url: str | None = None
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None

    raw_photo_prefix: str = "raw-photos"
    outline_prefix: str = "outlines"
    outline_cache_ttl_seconds: int = 3600

    max_upload_bytes: int = 10 * 1024 * 1024
    min_brightness: float = 35
    max_brightness: float = 235
    min_laplacian_variance: float = 80
    min_body_crop_ratio: float = 0.25

    yolo_model_path: str = "yolov8n.pt"
    modnet_model_path: str = "/models/modnet.ckpt"
    sentry_dsn: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
