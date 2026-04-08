"""데이터 뷰 조회 실행 이력 모델"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.metadata import Base


class ViewRunHistory(Base):
    __tablename__ = "view_run_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    data_view_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("data_view.id"), nullable=False
    )
    executed_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    parameter_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    row_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False)  # SUCCESS / FAILED
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    data_view: Mapped["DataView"] = relationship("DataView", back_populates="run_histories")  # noqa: F821
