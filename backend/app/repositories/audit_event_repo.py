"""감사 로그 메타 DB 접근 레이어"""
from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.models.audit_event import AuditEvent


class AuditEventRepo:
    def __init__(self, db: Session):
        self.db = db

    def create(self, entity_type: str, entity_id: str, action: str,
               before_json: str | None = None, after_json: str | None = None,
               actor: str | None = None) -> AuditEvent:
        """감사 로그 생성"""
        event = AuditEvent(
            id=new_id(),
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            before_json=before_json,
            after_json=after_json,
            actor=actor,
        )
        self.db.add(event)
        self.db.flush()
        return event

    def get_recent(self, limit: int = 100) -> list[AuditEvent]:
        return (
            self.db.query(AuditEvent)
            .order_by(AuditEvent.created_at.desc())
            .limit(limit)
            .all()
        )
