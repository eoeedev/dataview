"""
배치 작업 정의 모델.
Source DB → Target DB 데이터 이관 작업을 정의한다.
"""
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.metadata import Base
from app.models.base import SoftDeleteMixin, TimestampMixin


class BatchJob(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "batch_job"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Source DB 접속 정보
    source_connection_profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("connection_profile.id"), nullable=False
    )
    # Target DB 접속 정보
    target_connection_profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("connection_profile.id"), nullable=False
    )

    source_sql: Mapped[str] = mapped_column(Text, nullable=False)
    target_sql: Mapped[str] = mapped_column(Text, nullable=False)

    # 스케줄 설정
    cron_expression: Mapped[str | None] = mapped_column(String(100), nullable=True)
    timezone: Mapped[str] = mapped_column(String(50), default="Asia/Seoul", nullable=False)
    schedule_start_at: Mapped[str | None] = mapped_column(String(50), nullable=True)
    schedule_end_at: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # 실행 옵션
    fetch_size: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    chunk_size: Mapped[int] = mapped_column(Integer, default=500, nullable=False)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_parallel_runs: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    is_scheduled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # 관계
    source_connection: Mapped["ConnectionProfile"] = relationship(  # noqa: F821
        "ConnectionProfile", foreign_keys=[source_connection_profile_id]
    )
    target_connection: Mapped["ConnectionProfile"] = relationship(  # noqa: F821
        "ConnectionProfile", foreign_keys=[target_connection_profile_id]
    )
    params: Mapped[list["BatchJobParam"]] = relationship(
        "BatchJobParam", back_populates="batch_job", cascade="all, delete-orphan"
    )
    runs: Mapped[list["BatchJobRun"]] = relationship(
        "BatchJobRun", back_populates="batch_job"
    )
