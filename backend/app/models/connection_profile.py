"""
외부 DB 접속 정보 모델.
비밀번호는 암호화된 상태로 저장되며, 평문은 절대 저장/노출되지 않는다.
"""
from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.metadata import Base
from app.models.base import SoftDeleteMixin, TimestampMixin


class ConnectionProfile(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "connection_profile"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    db_type: Mapped[str] = mapped_column(String(20), nullable=False)  # ORACLE / POSTGRESQL
    host: Mapped[str] = mapped_column(String(500), nullable=False)
    port: Mapped[int] = mapped_column(Integer, nullable=False)
    database_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    service_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    schema_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    username: Mapped[str] = mapped_column(String(200), nullable=False)
    password_enc: Mapped[str] = mapped_column(Text, nullable=False)  # 암호화 저장
    dsn_override: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    last_tested_at: Mapped[str | None] = mapped_column(String(50), nullable=True)
    last_test_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    last_test_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # 역참조
    data_views: Mapped[list["DataView"]] = relationship(  # noqa: F821
        "DataView", back_populates="connection_profile", foreign_keys="DataView.connection_profile_id"
    )
