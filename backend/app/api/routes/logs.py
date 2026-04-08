"""로그 / 감사 이력 조회 API"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.audit_event_repo import AuditEventRepo

router = APIRouter(prefix="/api")


@router.get("/logs")
def get_logs(limit: int = 100, db: Session = Depends(get_db)):
    """최근 감사 로그 반환"""
    repo = AuditEventRepo(db)
    events = repo.get_recent(limit)
    return [
        {
            "id": e.id,
            "entity_type": e.entity_type,
            "entity_id": e.entity_id,
            "action": e.action,
            "actor": e.actor,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in events
    ]


@router.get("/audit-events")
def get_audit_events(limit: int = 100, db: Session = Depends(get_db)):
    """감사 이벤트 전체 반환 (before/after 포함)"""
    repo = AuditEventRepo(db)
    events = repo.get_recent(limit)
    return [
        {
            "id": e.id,
            "entity_type": e.entity_type,
            "entity_id": e.entity_id,
            "action": e.action,
            "before_json": e.before_json,
            "after_json": e.after_json,
            "actor": e.actor,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in events
    ]
