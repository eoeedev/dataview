"""DataView 요청/응답 스키마"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import ParamType


class DataViewParamSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    param_name: str
    label: str
    param_type: ParamType
    is_required: bool
    default_value: str | None
    options_json: str | None
    display_order: int


class DataViewParamCreate(BaseModel):
    param_name: str = Field(..., min_length=1, max_length=100)
    label: str = Field(..., min_length=1, max_length=200)
    param_type: ParamType
    is_required: bool = False
    default_value: str | None = None
    options_json: str | None = None
    display_order: int = 0


class DataViewCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category: str | None = None
    description: str | None = None
    connection_profile_id: str
    sql_text: str = Field(..., min_length=1)
    default_row_limit: int = Field(1000, ge=1, le=100000)
    menu_order: int = 0
    show_in_menu: bool = True
    is_favorite: bool = False
    is_active: bool = True
    params: list[DataViewParamCreate] = []


class DataViewUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    description: str | None = None
    connection_profile_id: str | None = None
    sql_text: str | None = None
    default_row_limit: int | None = Field(None, ge=1, le=100000)
    menu_order: int | None = None
    show_in_menu: bool | None = None
    is_favorite: bool | None = None
    is_active: bool | None = None
    params: list[DataViewParamCreate] | None = None


class DataViewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    category: str | None
    description: str | None
    connection_profile_id: str
    sql_text: str
    default_row_limit: int
    menu_order: int
    show_in_menu: bool
    is_favorite: bool
    is_active: bool
    version_no: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    params: list[DataViewParamSchema] = []


class DataViewLoadRequest(BaseModel):
    """데이터 뷰 조회 요청"""
    params: dict[str, str | int | float | bool | None] = {}
    row_limit: int | None = Field(None, ge=1, le=100000)


class DataViewLoadResponse(BaseModel):
    """데이터 뷰 조회 응답"""
    columns: list[str]
    rows: list[dict]
    row_count: int
    duration_ms: int
    run_id: str


class BulkLoadRequest(BaseModel):
    """멀티 로드 요청"""
    items: list[dict]  # [{view_id, params, row_limit}]
    concurrency: int = Field(2, ge=1, le=10)
