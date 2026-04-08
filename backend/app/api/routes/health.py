"""헬스 체크 엔드포인트"""
from fastapi import APIRouter

from app.db.session import check_db_connection

router = APIRouter()


@router.get("/health")
def health_check():
    """API 서버 및 메타 DB 연결 상태를 반환한다."""
    db_ok = check_db_connection()
    status = "ok" if db_ok else "degraded"
    return {
        "status": status,
        "db": "ok" if db_ok else "unreachable",
    }
