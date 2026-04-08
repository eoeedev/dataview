"""
ConnectionProfile 메타 DB 접근 레이어.
메타 DB(PostgreSQL) 에 대한 CRUD만 담당한다.
외부 DB 접속 자체는 executors 레이어에서 처리한다.
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.core.logging import get_logger
from app.models.connection_profile import ConnectionProfile

logger = get_logger(__name__)


class ConnectionProfileRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, include_deleted: bool = False) -> list[ConnectionProfile]:
        """활성 접속 정보 목록 반환"""
        q = self.db.query(ConnectionProfile)
        if not include_deleted:
            q = q.filter(ConnectionProfile.deleted_at.is_(None))
        return q.order_by(ConnectionProfile.name).all()

    def get_by_id(self, id: str) -> ConnectionProfile | None:
        """ID로 단건 조회 (소프트 삭제 포함)"""
        return self.db.query(ConnectionProfile).filter(ConnectionProfile.id == id).first()

    def get_active_by_id(self, id: str) -> ConnectionProfile | None:
        """활성 접속 정보 단건 조회"""
        return (
            self.db.query(ConnectionProfile)
            .filter(ConnectionProfile.id == id, ConnectionProfile.deleted_at.is_(None))
            .first()
        )

    def create(self, data: dict) -> ConnectionProfile:
        """새 접속 정보 생성"""
        profile = ConnectionProfile(id=new_id(), **data)
        self.db.add(profile)
        self.db.flush()
        logger.info(f"ConnectionProfile 생성: {profile.id} ({profile.name})")
        return profile

    def update(self, profile: ConnectionProfile, data: dict) -> ConnectionProfile:
        """접속 정보 수정"""
        for key, value in data.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        profile.version_no += 1
        self.db.flush()
        return profile

    def soft_delete(self, profile: ConnectionProfile) -> None:
        """소프트 삭제 (deleted_at 설정)"""
        profile.deleted_at = datetime.now(tz=timezone.utc)
        self.db.flush()
        logger.info(f"ConnectionProfile 소프트 삭제: {profile.id}")

    def update_test_result(
        self, profile: ConnectionProfile, status: str, message: str
    ) -> None:
        """연결 테스트 결과를 저장한다."""
        profile.last_tested_at = datetime.now(tz=timezone.utc).isoformat()
        profile.last_test_status = status
        profile.last_test_message = message
        self.db.flush()
