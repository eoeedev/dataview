"""
외부 DB 엔진 레지스트리.
ConnectionProfile 정보를 받아 SQLAlchemy 엔진을 생성하고 캐싱한다.
메타 DB와 완전히 분리되어 있다.
"""
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from app.core.enums import DbType
from app.core.logging import get_logger
from app.core.security import decrypt_password

logger = get_logger(__name__)

# 간단한 인메모리 캐시 (프로세스 수명 동안 유지)
_engine_cache: dict[str, Engine] = {}


def _build_url(profile) -> str:
    """
    ConnectionProfile 모델로부터 SQLAlchemy 접속 URL을 생성한다.
    dsn_override가 있으면 그것을 우선한다.
    """
    password = decrypt_password(profile.password_enc)

    if profile.dsn_override:
        # DSN 직접 지정 (Oracle TNS 등)
        return profile.dsn_override

    if profile.db_type == DbType.POSTGRESQL:
        db = profile.database_name or profile.service_name or "postgres"
        return (
            f"postgresql+psycopg://{profile.username}:{password}"
            f"@{profile.host}:{profile.port}/{db}"
        )
    elif profile.db_type == DbType.ORACLE:
        service = profile.service_name or profile.database_name or "XE"
        return (
            f"oracle+oracledb://{profile.username}:{password}"
            f"@{profile.host}:{profile.port}/?service_name={service}"
        )
    else:
        raise ValueError(f"지원하지 않는 DB 타입: {profile.db_type}")


def get_engine_for_profile(profile, cache: bool = True) -> Engine:
    """
    ConnectionProfile에 대응하는 SQLAlchemy 엔진을 반환한다.
    동일 profile_id에 대해 캐싱을 지원하며, cache=False이면 항상 새 엔진을 생성한다.
    """
    cache_key = f"{profile.id}:{profile.version_no}"

    if cache and cache_key in _engine_cache:
        return _engine_cache[cache_key]

    url = _build_url(profile)
    engine = create_engine(
        url,
        pool_size=2,
        max_overflow=3,
        pool_pre_ping=True,
        pool_timeout=10,
        connect_args={"connect_timeout": 10} if profile.db_type == DbType.POSTGRESQL else {},
    )
    if cache:
        _engine_cache[cache_key] = engine
        logger.info(f"외부 DB 엔진 캐시 등록: {profile.id} ({profile.name})")

    return engine


def invalidate_cache(profile_id: str) -> None:
    """접속 정보 변경 시 캐시를 무효화한다."""
    keys_to_remove = [k for k in _engine_cache if k.startswith(f"{profile_id}:")]
    for key in keys_to_remove:
        engine = _engine_cache.pop(key)
        engine.dispose()
    logger.info(f"외부 DB 엔진 캐시 무효화: {profile_id}")
