"""BatchJobRun / BatchJobRunError 메타 DB 접근 레이어"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.core.logging import get_logger
from app.models.batch_job_run import BatchJobRun
from app.models.batch_job_run_error import BatchJobRunError

logger = get_logger(__name__)


class BatchRunRepo:
    def __init__(self, db: Session):
        self.db = db

    def create_run(self, data: dict) -> BatchJobRun:
        """배치 실행 레코드 생성 (QUEUED 상태)"""
        run = BatchJobRun(id=new_id(), **data)
        self.db.add(run)
        self.db.flush()
        logger.info(f"BatchJobRun 생성: {run.id} (job={run.batch_job_id})")
        return run

    def get_by_id(self, run_id: str) -> BatchJobRun | None:
        return self.db.query(BatchJobRun).filter(BatchJobRun.id == run_id).first()

    def get_queued_runs(self, limit: int = 10) -> list[BatchJobRun]:
        """QUEUED 상태의 실행 대기 목록 반환 (워커 폴링용)"""
        return (
            self.db.query(BatchJobRun)
            .filter(BatchJobRun.status == "QUEUED")
            .order_by(BatchJobRun.queued_at)
            .limit(limit)
            .all()
        )

    def get_runs_by_job(self, job_id: str, limit: int = 50) -> list[BatchJobRun]:
        return (
            self.db.query(BatchJobRun)
            .filter(BatchJobRun.batch_job_id == job_id)
            .order_by(BatchJobRun.queued_at.desc())
            .limit(limit)
            .all()
        )

    def update_status(self, run: BatchJobRun, status: str, **kwargs) -> BatchJobRun:
        """실행 상태를 업데이트한다."""
        run.status = status
        for key, value in kwargs.items():
            if hasattr(run, key):
                setattr(run, key, value)
        self.db.flush()
        return run

    def mark_running(self, run: BatchJobRun) -> BatchJobRun:
        """RUNNING 상태로 변경"""
        return self.update_status(
            run, "RUNNING", started_at=datetime.now(tz=timezone.utc)
        )

    def mark_success(self, run: BatchJobRun, read_count: int, write_count: int) -> BatchJobRun:
        """SUCCESS 상태로 변경하고 처리 건수를 기록한다."""
        now = datetime.now(tz=timezone.utc)
        duration_ms = (
            int((now - run.started_at).total_seconds() * 1000) if run.started_at else None
        )
        return self.update_status(
            run,
            "SUCCESS",
            ended_at=now,
            duration_ms=duration_ms,
            read_count=read_count,
            write_count=write_count,
        )

    def mark_failed(self, run: BatchJobRun, error_summary: str, error_count: int = 0) -> BatchJobRun:
        """FAILED 상태로 변경하고 에러 요약을 기록한다."""
        now = datetime.now(tz=timezone.utc)
        duration_ms = (
            int((now - run.started_at).total_seconds() * 1000) if run.started_at else None
        )
        return self.update_status(
            run,
            "FAILED",
            ended_at=now,
            duration_ms=duration_ms,
            error_summary=error_summary,
            error_count=error_count,
        )

    def add_error(self, run_id: str, error_message: str, item_key: str | None = None,
                  error_code: str | None = None, payload_json: str | None = None) -> None:
        """배치 실행 건별 에러 추가"""
        err = BatchJobRunError(
            id=new_id(),
            batch_job_run_id=run_id,
            item_key=item_key,
            error_code=error_code,
            error_message=error_message,
            payload_json=payload_json,
            occurred_at=datetime.now(tz=timezone.utc),
        )
        self.db.add(err)
        self.db.flush()

    def get_errors_by_run(self, run_id: str, limit: int = 200) -> list[BatchJobRunError]:
        return (
            self.db.query(BatchJobRunError)
            .filter(BatchJobRunError.batch_job_run_id == run_id)
            .order_by(BatchJobRunError.occurred_at)
            .limit(limit)
            .all()
        )

    def get_recent_runs(self, limit: int = 20) -> list[BatchJobRun]:
        return (
            self.db.query(BatchJobRun)
            .order_by(BatchJobRun.queued_at.desc())
            .limit(limit)
            .all()
        )

    def get_recent_failures(self, limit: int = 10) -> list[BatchJobRun]:
        return (
            self.db.query(BatchJobRun)
            .filter(BatchJobRun.status == "FAILED")
            .order_by(BatchJobRun.queued_at.desc())
            .limit(limit)
            .all()
        )

    def count_running(self, job_id: str) -> int:
        """현재 RUNNING 상태인 실행 수 반환"""
        return (
            self.db.query(BatchJobRun)
            .filter(
                BatchJobRun.batch_job_id == job_id,
                BatchJobRun.status.in_(["QUEUED", "RUNNING"]),
            )
            .count()
        )
