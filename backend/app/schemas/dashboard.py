"""대시보드 응답 스키마"""
from pydantic import BaseModel


class DashboardSummary(BaseModel):
    """메인 화면 요약 통계"""
    total_data_views: int
    total_batch_jobs: int
    active_schedules: int
    recent_view_runs: list[dict]
    recent_batch_runs: list[dict]
    recent_failures: list[dict]
    recent_errors: list[dict]


class MenuItem(BaseModel):
    """사이드바 메뉴 아이템"""
    id: str
    name: str
    category: str | None
    menu_order: int
    is_favorite: bool


class MenuResponse(BaseModel):
    """사이드바 메뉴 전체 응답"""
    items: list[MenuItem]
