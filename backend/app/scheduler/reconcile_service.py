"""
스케줄 동기화 서비스.
메타 DB의 배치 정의를 읽어 APScheduler 잡과 동기화한다.
due 시점에 batch_job_run(QUEUED)을 생성하는 것이 유일한 역할이다.
"""
import json
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.enums import RunStatus, TriggerType
from app.core.ids import new_id
from app.core.logging import get_logger
from app.db.session import get_session_factory

logger = get_logger(__name__)

# 모듈 수준 스케줄러 참조 (reconcile_schedules에서 사용)
_scheduler: BackgroundScheduler | None = None


def set_scheduler(scheduler: BackgroundScheduler) -> None:
    """메인에서 스케줄러 인스턴스를 주입한다."""
    global _scheduler
    _scheduler = scheduler


def _enqueue_job(job_id: str, job_name: str) -> None:
    """
    배치 실행 대기 레코드를 생성한다.
    scheduler는 QUEUED 레코드를 만들기만 한다 — 실제 처리는 worker가 담당한다.
    """
    factory = get_session_factory()
    db = factory()
    try:
        from app.models.batch_job_run import BatchJobRun

        # 이미 QUEUED / RUNNING 상태인 런이 있으면 중복 실행 방지
        existing = (
            db.query(BatchJobRun)
            .filter(
                BatchJobRun.batch_job_id == job_id,
                BatchJobRun.status.in_([RunStatus.QUEUED, RunStatus.RUNNING]),
            )
            .first()
        )
        if existing:
            logger.debug(f"배치 중복 실행 방지: {job_name} (이미 {existing.status})")
            return

        run = BatchJobRun(
            id=new_id(),
            batch_job_id=job_id,
            trigger_type=TriggerType.SCHEDULED,
            status=RunStatus.QUEUED,
            parameter_json=json.dumps({}),
            queued_at=datetime.now(tz=timezone.utc),
            executed_by="scheduler",
        )
        db.add(run)
        db.commit()
        logger.info(f"배치 QUEUED 등록: {job_name} ({job_id})")
    except Exception as e:
        db.rollback()
        logger.error(f"배치 큐 등록 실패 ({job_name}): {e}")
    finally:
        db.close()


def reconcile_schedules() -> None:
    """
    메타 DB에서 활성 스케줄 목록을 읽어 APScheduler 잡을 동기화한다.
    - 새 배치: 잡 추가
    - 삭제/비활성 배치: 잡 제거
    - cron 변경: 잡 교체
    """
    global _scheduler
    if _scheduler is None:
        logger.warning("스케줄러 미초기화 — reconcile 건너뜀")
        return

    factory = get_session_factory()
    db = factory()
    try:
        from app.repositories.batch_job_repo import BatchJobRepo

        repo = BatchJobRepo(db)
        active_jobs = repo.get_active_scheduled()

        # 현재 스케줄된 잡 ID 목록 (reconcile 잡 제외)
        scheduled_ids = {
            job.id for job in _scheduler.get_jobs() if job.id != "reconcile"
        }
        active_ids = {f"batch_{j.id}" for j in active_jobs}

        # 삭제된 배치 잡 제거
        for job_id in scheduled_ids - active_ids:
            _scheduler.remove_job(job_id)
            logger.info(f"스케줄 제거: {job_id}")

        # 신규/변경 배치 잡 추가 또는 교체
        for job in active_jobs:
            job_id = f"batch_{job.id}"
            try:
                trigger = CronTrigger.from_crontab(
                    job.cron_expression, timezone=job.timezone
                )
                _scheduler.add_job(
                    _enqueue_job,
                    trigger=trigger,
                    id=job_id,
                    replace_existing=True,
                    args=[job.id, job.name],
                )
                logger.debug(f"스케줄 등록/갱신: {job.name} ({job.cron_expression})")
            except Exception as e:
                logger.error(f"스케줄 등록 실패 ({job.name}): {e}")

        logger.info(f"스케줄 동기화 완료: {len(active_jobs)}개 활성 배치")
    except Exception as e:
        logger.error(f"스케줄 동기화 오류: {e}")
    finally:
        db.close()
