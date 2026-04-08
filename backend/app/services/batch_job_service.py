"""
BatchJob 비즈니스 로직 서비스.
배치 정의 CRUD, 수동 실행 enqueue, 실행 이력 조회를 담당한다.
"""
import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.enums import RunStatus, TriggerType
from app.core.exceptions import BatchAlreadyRunningError, NotFoundError
from app.core.logging import get_logger
from app.executors.query_guard import validate_select_sql, validate_target_sql
from app.repositories.batch_job_repo import BatchJobRepo
from app.repositories.batch_run_repo import BatchRunRepo
from app.repositories.connection_profile_repo import ConnectionProfileRepo
from app.schemas.batch_job import BatchJobCreate, BatchJobResponse, BatchJobUpdate, BatchRunRequest
from app.schemas.batch_run import BatchJobRunErrorResponse, BatchJobRunResponse

logger = get_logger(__name__)


class BatchJobService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = BatchJobRepo(db)
        self.run_repo = BatchRunRepo(db)
        self.conn_repo = ConnectionProfileRepo(db)

    def list_jobs(self) -> list[BatchJobResponse]:
        jobs = self.repo.get_all()
        return [BatchJobResponse.model_validate(j) for j in jobs]

    def get_job(self, id: str) -> BatchJobResponse:
        job = self.repo.get_active_by_id(id)
        if not job:
            raise NotFoundError("BatchJob", id)
        return BatchJobResponse.model_validate(job)

    def create_job(self, data: BatchJobCreate) -> BatchJobResponse:
        """
        배치 작업을 생성한다.
        Source SQL은 SELECT, Target SQL은 INSERT/MERGE 검증을 통과해야 한다.
        """
        validate_select_sql(data.source_sql)
        validate_target_sql(data.target_sql)

        # Connection 존재 확인
        for conn_id in [data.source_connection_profile_id, data.target_connection_profile_id]:
            if not self.conn_repo.get_active_by_id(conn_id):
                raise NotFoundError("ConnectionProfile", conn_id)

        create_data = data.model_dump(exclude={"params"})
        params_data = [p.model_dump() for p in data.params]

        job = self.repo.create(create_data, params_data)
        return BatchJobResponse.model_validate(job)

    def update_job(self, id: str, data: BatchJobUpdate) -> BatchJobResponse:
        job = self.repo.get_active_by_id(id)
        if not job:
            raise NotFoundError("BatchJob", id)

        if data.source_sql is not None:
            validate_select_sql(data.source_sql)
        if data.target_sql is not None:
            validate_target_sql(data.target_sql)

        update_data = data.model_dump(exclude_none=True, exclude={"params"})
        params_data = [p.model_dump() for p in data.params] if data.params is not None else None

        job = self.repo.update(job, update_data, params_data)
        return BatchJobResponse.model_validate(job)

    def delete_job(self, id: str) -> None:
        job = self.repo.get_active_by_id(id)
        if not job:
            raise NotFoundError("BatchJob", id)
        self.repo.soft_delete(job)

    def enqueue_run(self, id: str, request: BatchRunRequest) -> BatchJobRunResponse:
        """
        배치 작업을 수동으로 실행 대기열에 넣는다.
        실제 실행은 worker 프로세스가 담당한다.
        max_parallel_runs 초과 시 예외를 발생시킨다.
        """
        job = self.repo.get_active_by_id(id)
        if not job:
            raise NotFoundError("BatchJob", id)

        # 동시 실행 수 제한 확인
        running_count = self.run_repo.count_running(id)
        if running_count >= job.max_parallel_runs:
            raise BatchAlreadyRunningError(
                f"최대 동시 실행 수({job.max_parallel_runs})를 초과했습니다. "
                f"현재 실행 중: {running_count}"
            )

        run_data = {
            "batch_job_id": id,
            "trigger_type": TriggerType.MANUAL,
            "status": RunStatus.QUEUED,
            "parameter_json": json.dumps(request.params, ensure_ascii=False),
            "queued_at": datetime.now(tz=timezone.utc),
            "executed_by": request.executed_by or "manual",
        }
        run = self.run_repo.create_run(run_data)
        logger.info(f"배치 수동 실행 큐 등록: {run.id} (job={id})")
        return BatchJobRunResponse.model_validate(run)

    def get_runs(self, id: str, limit: int = 50) -> list[BatchJobRunResponse]:
        job = self.repo.get_active_by_id(id)
        if not job:
            raise NotFoundError("BatchJob", id)
        runs = self.run_repo.get_runs_by_job(id, limit)
        return [BatchJobRunResponse.model_validate(r) for r in runs]

    def get_run(self, run_id: str) -> BatchJobRunResponse:
        run = self.run_repo.get_by_id(run_id)
        if not run:
            raise NotFoundError("BatchJobRun", run_id)
        return BatchJobRunResponse.model_validate(run)

    def get_run_errors(self, run_id: str) -> list[BatchJobRunErrorResponse]:
        run = self.run_repo.get_by_id(run_id)
        if not run:
            raise NotFoundError("BatchJobRun", run_id)
        errors = self.run_repo.get_errors_by_run(run_id)
        return [BatchJobRunErrorResponse.model_validate(e) for e in errors]
