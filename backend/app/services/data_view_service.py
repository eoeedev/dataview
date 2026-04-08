"""
DataView 비즈니스 로직 서비스.
데이터 뷰 CRUD, 파라미터 검증, 조회 이력 저장을 담당한다.
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.ids import new_id
from app.core.logging import get_logger
from app.executors.query_guard import validate_select_sql
from app.repositories.connection_profile_repo import ConnectionProfileRepo
from app.repositories.data_view_repo import DataViewRepo
from app.repositories.batch_run_repo import BatchRunRepo
from app.models.view_run_history import ViewRunHistory
from app.schemas.data_view import (
    DataViewCreate,
    DataViewLoadRequest,
    DataViewLoadResponse,
    DataViewResponse,
    DataViewUpdate,
)

logger = get_logger(__name__)


class DataViewService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = DataViewRepo(db)
        self.conn_repo = ConnectionProfileRepo(db)

    def list_views(self) -> list[DataViewResponse]:
        """데이터 뷰 전체 목록 반환"""
        views = self.repo.get_all()
        return [DataViewResponse.model_validate(v) for v in views]

    def get_view(self, id: str) -> DataViewResponse:
        view = self.repo.get_active_by_id(id)
        if not view:
            raise NotFoundError("DataView", id)
        return DataViewResponse.model_validate(view)

    def create_view(self, data: DataViewCreate) -> DataViewResponse:
        """
        데이터 뷰를 생성한다.
        SQL은 QueryGuard를 통해 SELECT 검증 후 저장된다.
        """
        # SQL 검증
        validate_select_sql(data.sql_text)

        # Connection 존재 확인
        conn = self.conn_repo.get_active_by_id(data.connection_profile_id)
        if not conn:
            raise NotFoundError("ConnectionProfile", data.connection_profile_id)

        create_data = data.model_dump(exclude={"params"})
        params_data = [p.model_dump() for p in data.params]

        view = self.repo.create(create_data, params_data)
        return DataViewResponse.model_validate(view)

    def update_view(self, id: str, data: DataViewUpdate) -> DataViewResponse:
        view = self.repo.get_active_by_id(id)
        if not view:
            raise NotFoundError("DataView", id)

        if data.sql_text is not None:
            validate_select_sql(data.sql_text)

        update_data = data.model_dump(exclude_none=True, exclude={"params"})
        params_data = [p.model_dump() for p in data.params] if data.params is not None else None

        view = self.repo.update(view, update_data, params_data)
        return DataViewResponse.model_validate(view)

    def delete_view(self, id: str) -> None:
        view = self.repo.get_active_by_id(id)
        if not view:
            raise NotFoundError("DataView", id)
        self.repo.soft_delete(view)

    def load_view(self, id: str, request: DataViewLoadRequest) -> DataViewLoadResponse:
        """
        데이터 뷰를 실제 실행해 결과를 반환한다.
        실행 이력(view_run_history)을 저장한다.
        """
        from app.executors.external_db_executor import execute_select

        view = self.repo.get_active_by_id(id)
        if not view:
            raise NotFoundError("DataView", id)

        conn = self.conn_repo.get_active_by_id(view.connection_profile_id)
        if not conn:
            raise NotFoundError("ConnectionProfile", view.connection_profile_id)

        row_limit = request.row_limit or view.default_row_limit
        started_at = datetime.now(tz=timezone.utc)
        run_id = new_id()
        import json

        # 요청에 없는 파라미터는 default_value로 채운다
        effective_params = dict(request.params)
        for p in view.params:
            if p.param_name not in effective_params and p.default_value is not None:
                effective_params[p.param_name] = p.default_value

        try:
            columns, rows, duration_ms = execute_select(
                conn, view.sql_text, effective_params, row_limit
            )

            # 성공 이력 저장
            history = ViewRunHistory(
                id=run_id,
                data_view_id=id,
                executed_by="system",
                parameter_json=json.dumps(effective_params, ensure_ascii=False),
                row_count=len(rows),
                duration_ms=duration_ms,
                status="SUCCESS",
                started_at=started_at,
                ended_at=datetime.now(tz=timezone.utc),
            )
            self.db.add(history)
            self.db.flush()

            return DataViewLoadResponse(
                columns=columns,
                rows=rows,
                row_count=len(rows),
                duration_ms=duration_ms,
                run_id=run_id,
            )

        except Exception as e:
            # 실패 이력 저장
            history = ViewRunHistory(
                id=run_id,
                data_view_id=id,
                executed_by="system",
                parameter_json=json.dumps(effective_params, ensure_ascii=False),
                row_count=0,
                duration_ms=0,
                status="FAILED",
                error_message=str(e)[:1000],
                started_at=started_at,
                ended_at=datetime.now(tz=timezone.utc),
            )
            self.db.add(history)
            self.db.flush()
            raise

    def get_history(self, id: str, limit: int = 50) -> list[dict]:
        """조회 이력 반환"""
        view = self.repo.get_active_by_id(id)
        if not view:
            raise NotFoundError("DataView", id)

        histories = (
            self.db.query(ViewRunHistory)
            .filter(ViewRunHistory.data_view_id == id)
            .order_by(ViewRunHistory.started_at.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "id": h.id,
                "status": h.status,
                "row_count": h.row_count,
                "duration_ms": h.duration_ms,
                "started_at": h.started_at.isoformat() if h.started_at else None,
                "error_message": h.error_message,
            }
            for h in histories
        ]
