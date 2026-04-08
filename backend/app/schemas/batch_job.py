"""BatchJob 요청/응답 스키마"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import ParamType


class BatchJobParamSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    param_name: str
    label: str
    param_type: ParamType
    is_required: bool
    default_value: str | None
    display_order: int


class BatchJobParamCreate(BaseModel):
    param_name: str = Field(..., min_length=1, max_length=100)
    label: str = Field(..., min_length=1, max_length=200)
    param_type: ParamType
    is_required: bool = False
    default_value: str | None = None
    display_order: int = 0


class BatchJobCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category: str | None = None
    description: str | None = None
    source_connection_profile_id: str
    target_connection_profile_id: str
    source_sql: str = Field(..., min_length=1)
    target_sql: str = Field(..., min_length=1)
    cron_expression: str | None = None
    timezone: str = "Asia/Seoul"
    schedule_start_at: str | None = None
    schedule_end_at: str | None = None
    fetch_size: int = Field(1000, ge=1)
    chunk_size: int = Field(500, ge=1)
    retry_count: int = Field(0, ge=0, le=10)
    max_parallel_runs: int = Field(1, ge=1, le=10)
    is_scheduled: bool = False
    is_active: bool = True
    params: list[BatchJobParamCreate] = []


class BatchJobUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    description: str | None = None
    source_connection_profile_id: str | None = None
    target_connection_profile_id: str | None = None
    source_sql: str | None = None
    target_sql: str | None = None
    cron_expression: str | None = None
    timezone: str | None = None
    schedule_start_at: str | None = None
    schedule_end_at: str | None = None
    fetch_size: int | None = None
    chunk_size: int | None = None
    retry_count: int | None = None
    max_parallel_runs: int | None = None
    is_scheduled: bool | None = None
    is_active: bool | None = None
    params: list[BatchJobParamCreate] | None = None


class BatchJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    category: str | None
    description: str | None
    source_connection_profile_id: str
    target_connection_profile_id: str
    source_sql: str
    target_sql: str
    cron_expression: str | None
    timezone: str
    schedule_start_at: str | None
    schedule_end_at: str | None
    fetch_size: int
    chunk_size: int
    retry_count: int
    max_parallel_runs: int
    is_scheduled: bool
    is_active: bool
    version_no: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    params: list[BatchJobParamSchema] = []


class BatchRunRequest(BaseModel):
    """배치 수동 실행 요청"""
    params: dict[str, str | int | float | bool | None] = {}
    executed_by: str | None = None
