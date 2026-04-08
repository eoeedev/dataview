"""데이터 뷰 SQL 파라미터 정의 모델"""
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.metadata import Base


class DataViewParam(Base):
    __tablename__ = "data_view_param"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    data_view_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("data_view.id"), nullable=False
    )
    param_name: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(200), nullable=False)
    param_type: Mapped[str] = mapped_column(String(20), nullable=False)  # ParamType enum
    is_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    default_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    options_json: Mapped[str | None] = mapped_column(Text, nullable=True)  # SELECT 타입용 JSON
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    data_view: Mapped["DataView"] = relationship("DataView", back_populates="params")  # noqa: F821
