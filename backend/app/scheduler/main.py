"""
배치 스케줄러 프로세스 진입점.

API 서버와 완전히 분리된 별도 프로세스로 실행된다.
역할: 활성 배치 정의를 읽어 cron 스케줄을 관리하고,
      due 시점이 되면 batch_job_run(status=QUEUED)를 생성한다.
실제 이관 처리는 절대 하지 않는다.
"""
import signal
import sys
import time

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.scheduler.reconcile_service import reconcile_schedules, set_scheduler

logger = get_logger(__name__)
_running = True


def _shutdown_handler(signum, frame):
    global _running
    logger.info("스케줄러 종료 신호 수신")
    _running = False


def main():
    """스케줄러 프로세스 메인 루프"""
    setup_logging()
    settings = get_settings()

    logger.info("배치 스케줄러 시작")

    signal.signal(signal.SIGTERM, _shutdown_handler)
    signal.signal(signal.SIGINT, _shutdown_handler)

    scheduler = BackgroundScheduler(timezone="Asia/Seoul")
    set_scheduler(scheduler)  # reconcile_service에 스케줄러 주입

    # 주기적으로 배치 정의를 다시 읽어 스케줄을 동기화한다
    scheduler.add_job(
        reconcile_schedules,
        trigger="interval",
        seconds=settings.SCHEDULER_INTERVAL_SECONDS,
        id="reconcile",
        replace_existing=True,
    )

    scheduler.start()
    logger.info(
        f"스케줄러 기동 완료 (reconcile 주기: {settings.SCHEDULER_INTERVAL_SECONDS}초)"
    )

    # 최초 1회 즉시 동기화
    reconcile_schedules()

    try:
        while _running:
            time.sleep(1)
    finally:
        scheduler.shutdown(wait=False)
        logger.info("스케줄러 종료 완료")


if __name__ == "__main__":
    sys.path.insert(0, ".")
    main()
