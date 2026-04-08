"""배치 작업 실행 이력 모델"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.metadata import Base


class BatchJobRun(Base):
    __tablename__ = "batch_job_run"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    batch_job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("batch_job.id"), nullable=False
    )
    trigger_type: Mapped[str] = mapped_column(String(20), nullable=False)  # TriggerType enum
    status: Mapped[str] = mapped_column(String(20), nullable=False)        # RunStatus enum
    parameter_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    queued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    read_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    write_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    executed_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    retry_of_run_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("batch_job_run.id"), nullable=True
    )
    correlation_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    # 관계
    batch_job: Mapped["BatchJob"] = relationship("BatchJob", back_populates="runs")  # noqa: F821
    errors: Mapped[list["BatchJobRunError"]] = relationship(
        "BatchJobRunError", back_populates="run"
    )
