"""BatchJobRun / BatchJobRunError 응답 스키마"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BatchJobRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    batch_job_id: str
    trigger_type: str
    status: str
    parameter_json: str | None
    queued_at: datetime
    started_at: datetime | None
    ended_at: datetime | None
    duration_ms: int | None
    read_count: int
    write_count: int
    error_count: int
    error_summary: str | None
    executed_by: str | None
    retry_of_run_id: str | None
    correlation_id: str | None


class BatchJobRunErrorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    batch_job_run_id: str
    item_key: str | None
    error_code: str | None
    error_message: str
    payload_json: str | None
    occurred_at: datetime
