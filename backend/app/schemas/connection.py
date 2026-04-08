"""
Connection Profile 요청/응답 스키마.
비밀번호(password)는 응답에 절대 포함하지 않는다.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConnectionProfileCreate(BaseModel):
    """접속 정보 생성 요청"""
    name: str = Field(..., min_length=1, max_length=200)
    db_type: str = Field(..., pattern="^(ORACLE|POSTGRESQL)$")
    host: str = Field(..., min_length=1, max_length=500)
    port: int = Field(..., ge=1, le=65535)
    database_name: str | None = None
    service_name: str | None = None
    schema_name: str | None = None
    username: str = Field(..., min_length=1, max_length=200)
    password: str = Field(..., min_length=1)  # 평문 수신 → 암호화 후 저장
    dsn_override: str | None = None
    is_active: bool = True


class ConnectionProfileUpdate(BaseModel):
    """접속 정보 수정 요청 (부분 업데이트)"""
    name: str | None = None
    db_type: str | None = Field(None, pattern="^(ORACLE|POSTGRESQL)$")
    host: str | None = None
    port: int | None = Field(None, ge=1, le=65535)
    database_name: str | None = None
    service_name: str | None = None
    schema_name: str | None = None
    username: str | None = None
    password: str | None = None  # None이면 비밀번호 변경 없음
    dsn_override: str | None = None
    is_active: bool | None = None


class ConnectionProfileResponse(BaseModel):
    """접속 정보 응답 — 비밀번호는 절대 포함 안 함"""
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    db_type: str
    host: str
    port: int
    database_name: str | None
    service_name: str | None
    schema_name: str | None
    username: str
    dsn_override: str | None
    is_active: bool
    version_no: int
    last_tested_at: str | None
    last_test_status: str | None
    last_test_message: str | None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
