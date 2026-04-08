"""
모든 모델에서 공통으로 사용하는 믹스인 클래스.
- TimestampMixin: created_at, updated_at 자동 관리
- SoftDeleteMixin: deleted_at 기반 소프트 삭제
"""
from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column


class TimestampMixin:
    """생성/수정 시각을 자동으로 관리한다."""
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class SoftDeleteMixin:
    """
    소프트 삭제를 지원한다.
    deleted_at이 NULL이면 활성 레코드, NULL이 아니면 삭제된 레코드다.
    하드 DELETE를 기본으로 사용하지 않는다.
    """
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
