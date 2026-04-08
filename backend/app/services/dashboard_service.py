"""대시보드 요약 데이터 서비스"""
from sqlalchemy.orm import Session

from app.repositories.batch_job_repo import BatchJobRepo
from app.repositories.batch_run_repo import BatchRunRepo
from app.repositories.data_view_repo import DataViewRepo
from app.schemas.dashboard import DashboardSummary


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_summary(self) -> DashboardSummary:
        """메인 화면에 표시할 요약 통계를 반환한다."""
        view_repo = DataViewRepo(self.db)
        job_repo = BatchJobRepo(self.db)
        run_repo = BatchRunRepo(self.db)

        # 최근 조회 이력
        from app.models.view_run_history import ViewRunHistory
        recent_view_runs = (
            self.db.query(ViewRunHistory)
            .order_by(ViewRunHistory.started_at.desc())
            .limit(10)
            .all()
        )

        recent_batch_runs = run_repo.get_recent_runs(10)
        recent_failures = run_repo.get_recent_failures(5)

        return DashboardSummary(
            total_data_views=view_repo.count_active(),
            total_batch_jobs=job_repo.count_active(),
            active_schedules=job_repo.count_active_schedules(),
            recent_view_runs=[
                {
                    "id": r.id,
                    "data_view_id": r.data_view_id,
                    "status": r.status,
                    "row_count": r.row_count,
                    "duration_ms": r.duration_ms,
                    "started_at": r.started_at.isoformat() if r.started_at else None,
                }
                for r in recent_view_runs
            ],
            recent_batch_runs=[
                {
                    "id": r.id,
                    "batch_job_id": r.batch_job_id,
                    "status": r.status,
                    "trigger_type": r.trigger_type,
                    "write_count": r.write_count,
                    "queued_at": r.queued_at.isoformat() if r.queued_at else None,
                }
                for r in recent_batch_runs
            ],
            recent_failures=[
                {
                    "id": r.id,
                    "batch_job_id": r.batch_job_id,
                    "status": r.status,
                    "error_summary": r.error_summary,
                    "queued_at": r.queued_at.isoformat() if r.queued_at else None,
                }
                for r in recent_failures
            ],
            recent_errors=[],
        )
