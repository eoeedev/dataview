"""
DataView 메타 DB 접근 레이어.
DataView와 DataViewParam CRUD를 담당한다.
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.core.logging import get_logger
from app.models.data_view import DataView
from app.models.data_view_param import DataViewParam

logger = get_logger(__name__)


class DataViewRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, include_deleted: bool = False) -> list[DataView]:
        """데이터 뷰 전체 목록 반환"""
        q = self.db.query(DataView)
        if not include_deleted:
            q = q.filter(DataView.deleted_at.is_(None))
        return q.order_by(DataView.menu_order, DataView.name).all()

    def get_menu_items(self) -> list[DataView]:
        """사이드바에 노출할 메뉴 항목 반환"""
        return (
            self.db.query(DataView)
            .filter(
                DataView.deleted_at.is_(None),
                DataView.show_in_menu == True,  # noqa: E712
                DataView.is_active == True,  # noqa: E712
            )
            .order_by(DataView.menu_order, DataView.name)
            .all()
        )

    def get_by_id(self, id: str) -> DataView | None:
        return self.db.query(DataView).filter(DataView.id == id).first()

    def get_active_by_id(self, id: str) -> DataView | None:
        return (
            self.db.query(DataView)
            .filter(DataView.id == id, DataView.deleted_at.is_(None))
            .first()
        )

    def create(self, data: dict, params: list[dict]) -> DataView:
        """데이터 뷰와 파라미터를 함께 생성한다."""
        view = DataView(id=new_id(), **data)
        self.db.add(view)
        self.db.flush()

        for p in params:
            param = DataViewParam(id=new_id(), data_view_id=view.id, **p)
            self.db.add(param)

        self.db.flush()
        logger.info(f"DataView 생성: {view.id} ({view.name})")
        return view

    def update(self, view: DataView, data: dict, params: list[dict] | None) -> DataView:
        """데이터 뷰 수정. params가 None이 아니면 파라미터 전체 교체한다."""
        for key, value in data.items():
            if hasattr(view, key):
                setattr(view, key, value)
        view.version_no += 1

        if params is not None:
            # 기존 파라미터 삭제 후 재생성
            for param in view.params:
                self.db.delete(param)
            self.db.flush()
            for p in params:
                param = DataViewParam(id=new_id(), data_view_id=view.id, **p)
                self.db.add(param)

        self.db.flush()
        return view

    def soft_delete(self, view: DataView) -> None:
        """소프트 삭제"""
        view.deleted_at = datetime.now(tz=timezone.utc)
        self.db.flush()
        logger.info(f"DataView 소프트 삭제: {view.id}")

    def count_active(self) -> int:
        return (
            self.db.query(DataView)
            .filter(DataView.deleted_at.is_(None), DataView.is_active == True)  # noqa: E712
            .count()
        )
