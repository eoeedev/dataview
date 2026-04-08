"""배치 실행 건별 에러 상세 모델"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.metadata import Base


class BatchJobRunError(Base):
    __tablename__ = "batch_job_run_error"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    batch_job_run_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("batch_job_run.id"), nullable=False
    )
    item_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    error_message: Mapped[str] = mapped_column(Text, nullable=False)
    payload_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    run: Mapped["BatchJobRun"] = relationship("BatchJobRun", back_populates="errors")  # noqa: F821
