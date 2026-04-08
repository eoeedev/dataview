"""
애플리케이션 전체 설정 관리 모듈.
Pydantic Settings를 사용해 .env 파일과 환경 변수에서 설정을 로드한다.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # 메타 DB (PostgreSQL)
    META_DB_URL: str = "postgresql+psycopg://webapp_user:webapp_pass@localhost:5432/webapp_meta"

    # 앱 설정
    APP_ENV: str = "development"
    APP_SECRET_KEY: str = "change-me-in-production-at-least-32-chars!!"
    LOG_LEVEL: str = "INFO"

    # 워커 설정
    WORKER_POLL_INTERVAL_SECONDS: int = 5
    WORKER_MAX_PARALLEL_JOBS: int = 4

    # 스케줄러 설정
    SCHEDULER_INTERVAL_SECONDS: int = 30

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == "development"


@lru_cache
def get_settings() -> Settings:
    """설정 싱글턴 반환 (최초 1회 로드 후 캐싱)"""
    return Settings()
