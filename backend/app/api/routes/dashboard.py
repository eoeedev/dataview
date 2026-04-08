"""대시보드 및 메뉴 API"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.data_view_repo import DataViewRepo
from app.schemas.dashboard import DashboardSummary, MenuResponse, MenuItem
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api")


@router.get("/dashboard/summary", response_model=DashboardSummary)
def get_dashboard_summary(db: Session = Depends(get_db)):
    """메인 화면 요약 통계 반환"""
    svc = DashboardService(db)
    return svc.get_summary()


@router.get("/menu", response_model=MenuResponse)
def get_menu(db: Session = Depends(get_db)):
    """사이드바에 표시할 데이터 뷰 메뉴 목록 반환"""
    repo = DataViewRepo(db)
    items = repo.get_menu_items()
    return MenuResponse(
        items=[
            MenuItem(
                id=v.id,
                name=v.name,
                category=v.category,
                menu_order=v.menu_order,
                is_favorite=v.is_favorite,
            )
            for v in items
        ]
    )
