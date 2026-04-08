"""
pytest 공통 fixture.
SQLite 인메모리 DB + mock을 사용해 PostgreSQL 없이 unit/api 테스트가 가능하다.
실제 통합 테스트(integration/)는 별도로 PostgreSQL이 필요하다.
"""
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.metadata import Base
from app.db.session import get_db
from app.main import app

# 테스트용 SQLite 인메모리 DB (PostgreSQL 구문 차이 주의)
TEST_DB_URL = "sqlite:///:memory:"


@pytest.fixture(scope="session")
def engine():
    """세션 스코프 테스트 엔진"""
    eng = create_engine(
        TEST_DB_URL,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=eng)
    yield eng
    Base.metadata.drop_all(bind=eng)
    eng.dispose()


@pytest.fixture
def db_session(engine):
    """격리된 DB 세션 — 테스트 후 롤백"""
    connection = engine.connect()
    transaction = connection.begin()
    SessionFactory = sessionmaker(bind=connection, autocommit=False, autoflush=False)
    session = SessionFactory()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    """
    FastAPI TestClient.
    - DB 세션을 테스트용 SQLite 세션으로 교체
    - check_db_connection()을 모킹해 PostgreSQL 없이 실행 가능
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    # lifespan과 health endpoint의 실제 DB 연결 체크를 mock으로 우회
    # main.py에서 이미 import한 참조도 함께 패치해야 함
    with patch("app.main.check_db_connection", return_value=True), \
         patch("app.api.routes.health.check_db_connection", return_value=True), \
         patch("app.main.get_engine"):
        with TestClient(app) as c:
            yield c

    app.dependency_overrides.clear()
