"""
데이터 뷰 정의 모델.
사용자가 등록한 SQL 조회 정의. 메뉴에 노출되어 데이터 조회에 사용된다.
"""
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.metadata import Base
from app.models.base import SoftDeleteMixin, TimestampMixin


class DataView(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "data_view"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    connection_profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("connection_profile.id"), nullable=False
    )
    sql_text: Mapped[str] = mapped_column(Text, nullable=False)
    default_row_limit: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    menu_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    show_in_menu: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # 관계
    connection_profile: Mapped["ConnectionProfile"] = relationship(  # noqa: F821
        "ConnectionProfile", back_populates="data_views", foreign_keys=[connection_profile_id]
    )
    params: Mapped[list["DataViewParam"]] = relationship(
        "DataViewParam", back_populates="data_view", cascade="all, delete-orphan"
    )
    run_histories: Mapped[list["ViewRunHistory"]] = relationship(
        "ViewRunHistory", back_populates="data_view"
    )
