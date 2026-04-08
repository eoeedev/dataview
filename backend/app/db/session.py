"""
메타 DB (PostgreSQL) 세션 관리 모듈.
SQLAlchemy 2.x 동기 세션을 사용한다.
외부 DB(Oracle/PostgreSQL) 접근은 executors 레이어에서 별도로 처리한다.
"""
from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# 엔진은 앱 시작 시 1회 생성
_engine = None
_SessionLocal = None


def get_engine():
    """SQLAlchemy 엔진 싱글턴 반환"""
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(
            settings.META_DB_URL,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,  # 커넥션 유효성 사전 확인
            echo=False,
        )
        logger.info("메타 DB 엔진 초기화 완료")
    return _engine


def get_session_factory() -> sessionmaker:
    """세션 팩토리 싱글턴 반환"""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            bind=get_engine(),
            autocommit=False,
            autoflush=False,
        )
    return _SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI Dependency Injection용 DB 세션 생성기.
    요청 처리 후 세션을 자동으로 닫는다.
    """
    factory = get_session_factory()
    db = factory()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def check_db_connection() -> bool:
    """DB 연결 상태를 확인한다. health check에 사용된다."""
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"메타 DB 연결 실패: {e}")
        return False
