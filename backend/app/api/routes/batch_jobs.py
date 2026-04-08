"""BatchJob CRUD + 실행 API"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.exceptions import BatchAlreadyRunningError, NotFoundError, QueryGuardError
from app.db.session import get_db
from app.schemas.batch_job import BatchJobCreate, BatchJobResponse, BatchJobUpdate, BatchRunRequest
from app.schemas.batch_run import BatchJobRunErrorResponse, BatchJobRunResponse
from app.schemas.common import MessageResponse
from app.services.batch_job_service import BatchJobService

router = APIRouter(prefix="/api")


@router.get("/batch-jobs", response_model=list[BatchJobResponse])
def list_batch_jobs(db: Session = Depends(get_db)):
    svc = BatchJobService(db)
    return svc.list_jobs()


@router.post("/batch-jobs", response_model=BatchJobResponse, status_code=status.HTTP_201_CREATED)
def create_batch_job(data: BatchJobCreate, db: Session = Depends(get_db)):
    try:
        svc = BatchJobService(db)
        return svc.create_job(data)
    except (QueryGuardError, NotFoundError) as e:
        code = 422 if isinstance(e, QueryGuardError) else 404
        raise HTTPException(status_code=code, detail=str(e))


@router.get("/batch-jobs/{id}", response_model=BatchJobResponse)
def get_batch_job(id: str, db: Session = Depends(get_db)):
    try:
        svc = BatchJobService(db)
        return svc.get_job(id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/batch-jobs/{id}", response_model=BatchJobResponse)
def update_batch_job(id: str, data: BatchJobUpdate, db: Session = Depends(get_db)):
    try:
        svc = BatchJobService(db)
        return svc.update_job(id, data)
    except (QueryGuardError, NotFoundError) as e:
        code = 422 if isinstance(e, QueryGuardError) else 404
        raise HTTPException(status_code=code, detail=str(e))


@router.post("/batch-jobs/{id}/run", response_model=BatchJobRunResponse)
def run_batch_job(id: str, request: BatchRunRequest, db: Session = Depends(get_db)):
    """배치 작업을 수동으로 실행 대기열에 등록한다."""
    try:
        svc = BatchJobService(db)
        return svc.enqueue_run(id, request)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except BatchAlreadyRunningError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/batch-jobs/{id}/runs", response_model=list[BatchJobRunResponse])
def get_batch_runs(id: str, limit: int = 50, db: Session = Depends(get_db)):
    try:
        svc = BatchJobService(db)
        return svc.get_runs(id, limit)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/batch-runs/{run_id}", response_model=BatchJobRunResponse)
def get_batch_run(run_id: str, db: Session = Depends(get_db)):
    try:
        svc = BatchJobService(db)
        return svc.get_run(run_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/batch-runs/{run_id}/errors", response_model=list[BatchJobRunErrorResponse])
def get_run_errors(run_id: str, db: Session = Depends(get_db)):
    try:
        svc = BatchJobService(db)
        return svc.get_run_errors(run_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/batch-jobs/{id}", response_model=MessageResponse)
def delete_batch_job(id: str, db: Session = Depends(get_db)):
    try:
        svc = BatchJobService(db)
        svc.delete_job(id)
        return MessageResponse(message="삭제되었습니다.")
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
