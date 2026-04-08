"""
Connection 비즈니스 로직 서비스.
접속 정보 CRUD, 연결 테스트, 암호화 처리를 담당한다.
"""
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.logging import get_logger
from app.core.security import encrypt_password
from app.executors import engine_registry, external_db_executor
from app.repositories.connection_profile_repo import ConnectionProfileRepo
from app.schemas.connection import (
    ConnectionProfileCreate,
    ConnectionProfileResponse,
    ConnectionProfileUpdate,
)

logger = get_logger(__name__)


class ConnectionService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ConnectionProfileRepo(db)

    def list_connections(self) -> list[ConnectionProfileResponse]:
        """활성 접속 정보 목록 반환"""
        profiles = self.repo.get_all()
        return [ConnectionProfileResponse.model_validate(p) for p in profiles]

    def get_connection(self, id: str) -> ConnectionProfileResponse:
        """접속 정보 단건 조회"""
        profile = self.repo.get_active_by_id(id)
        if not profile:
            raise NotFoundError("ConnectionProfile", id)
        return ConnectionProfileResponse.model_validate(profile)

    def create_connection(self, data: ConnectionProfileCreate) -> ConnectionProfileResponse:
        """
        새 접속 정보를 생성한다.
        비밀번호는 암호화하여 저장한다.
        """
        create_data = data.model_dump(exclude={"password"})
        create_data["password_enc"] = encrypt_password(data.password)
        profile = self.repo.create(create_data)
        logger.info(f"접속 정보 생성: {profile.id}")
        return ConnectionProfileResponse.model_validate(profile)

    def update_connection(self, id: str, data: ConnectionProfileUpdate) -> ConnectionProfileResponse:
        """
        접속 정보를 수정한다.
        password가 None이면 기존 비밀번호를 유지한다.
        """
        profile = self.repo.get_active_by_id(id)
        if not profile:
            raise NotFoundError("ConnectionProfile", id)

        update_data = data.model_dump(exclude_none=True, exclude={"password"})
        if data.password is not None:
            update_data["password_enc"] = encrypt_password(data.password)
            # 비밀번호 변경 시 엔진 캐시 무효화
            engine_registry.invalidate_cache(id)

        profile = self.repo.update(profile, update_data)
        return ConnectionProfileResponse.model_validate(profile)

    def delete_connection(self, id: str) -> None:
        """소프트 삭제"""
        profile = self.repo.get_active_by_id(id)
        if not profile:
            raise NotFoundError("ConnectionProfile", id)
        engine_registry.invalidate_cache(id)
        self.repo.soft_delete(profile)

    def test_connection(self, id: str) -> dict:
        """
        접속 정보로 실제 연결을 테스트한다.
        테스트 결과(성공/실패, 메시지)를 DB에 저장한다.
        """
        profile = self.repo.get_active_by_id(id)
        if not profile:
            raise NotFoundError("ConnectionProfile", id)

        success, message = external_db_executor.test_connection(profile)
        status = "SUCCESS" if success else "FAILED"
        self.repo.update_test_result(profile, status, message)

        return {"success": success, "message": message, "status": status}
