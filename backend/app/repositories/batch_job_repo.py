"""BatchJob / BatchJobParam 메타 DB 접근 레이어"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.core.logging import get_logger
from app.models.batch_job import BatchJob
from app.models.batch_job_param import BatchJobParam

logger = get_logger(__name__)


class BatchJobRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, include_deleted: bool = False) -> list[BatchJob]:
        q = self.db.query(BatchJob)
        if not include_deleted:
            q = q.filter(BatchJob.deleted_at.is_(None))
        return q.order_by(BatchJob.name).all()

    def get_active_scheduled(self) -> list[BatchJob]:
        """스케줄이 활성화된 배치 목록 반환 (스케줄러용)"""
        return (
            self.db.query(BatchJob)
            .filter(
                BatchJob.deleted_at.is_(None),
                BatchJob.is_active == True,  # noqa: E712
                BatchJob.is_scheduled == True,  # noqa: E712
                BatchJob.cron_expression.isnot(None),
            )
            .all()
        )

    def get_by_id(self, id: str) -> BatchJob | None:
        return self.db.query(BatchJob).filter(BatchJob.id == id).first()

    def get_active_by_id(self, id: str) -> BatchJob | None:
        return (
            self.db.query(BatchJob)
            .filter(BatchJob.id == id, BatchJob.deleted_at.is_(None))
            .first()
        )

    def create(self, data: dict, params: list[dict]) -> BatchJob:
        job = BatchJob(id=new_id(), **data)
        self.db.add(job)
        self.db.flush()

        for p in params:
            param = BatchJobParam(id=new_id(), batch_job_id=job.id, **p)
            self.db.add(param)

        self.db.flush()
        logger.info(f"BatchJob 생성: {job.id} ({job.name})")
        return job

    def update(self, job: BatchJob, data: dict, params: list[dict] | None) -> BatchJob:
        for key, value in data.items():
            if hasattr(job, key):
                setattr(job, key, value)
        job.version_no += 1

        if params is not None:
            for param in job.params:
                self.db.delete(param)
            self.db.flush()
            for p in params:
                param = BatchJobParam(id=new_id(), batch_job_id=job.id, **p)
                self.db.add(param)

        self.db.flush()
        return job

    def soft_delete(self, job: BatchJob) -> None:
        job.deleted_at = datetime.now(tz=timezone.utc)
        self.db.flush()

    def count_active(self) -> int:
        return (
            self.db.query(BatchJob)
            .filter(BatchJob.deleted_at.is_(None), BatchJob.is_active == True)  # noqa: E712
            .count()
        )

    def count_active_schedules(self) -> int:
        return (
            self.db.query(BatchJob)
            .filter(
                BatchJob.deleted_at.is_(None),
                BatchJob.is_active == True,  # noqa: E712
                BatchJob.is_scheduled == True,  # noqa: E712
            )
            .count()
        )
