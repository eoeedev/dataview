"""배치 작업 SQL 파라미터 정의 모델"""
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.metadata import Base


class BatchJobParam(Base):
    __tablename__ = "batch_job_param"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    batch_job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("batch_job.id"), nullable=False
    )
    param_name: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(200), nullable=False)
    param_type: Mapped[str] = mapped_column(String(20), nullable=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    default_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    batch_job: Mapped["BatchJob"] = relationship("BatchJob", back_populates="params")  # noqa: F821
