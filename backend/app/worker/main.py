"""
배치 워커 프로세스 진입점.

API 서버, 스케줄러와 완전히 분리된 별도 프로세스로 실행된다.
역할: QUEUED 상태의 batch_job_run을 polling하여 실제 데이터 이관을 수행한다.
"""
import signal
import sys
import time

from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.db.session import get_session_factory
from app.worker.poller import process_one_run

logger = get_logger(__name__)
_running = True


def _shutdown_handler(signum, frame):
    global _running
    logger.info("워커 종료 신호 수신")
    _running = False


def main():
    """워커 프로세스 메인 폴링 루프"""
    setup_logging()
    settings = get_settings()

    logger.info("배치 워커 시작")
    signal.signal(signal.SIGTERM, _shutdown_handler)
    signal.signal(signal.SIGINT, _shutdown_handler)

    factory = get_session_factory()
    poll_interval = settings.WORKER_POLL_INTERVAL_SECONDS

    while _running:
        db = factory()
        try:
            processed = process_one_run(db)
            if not processed:
                # 처리할 런이 없으면 잠시 대기
                time.sleep(poll_interval)
        except Exception as e:
            logger.error(f"워커 루프 오류: {e}")
            time.sleep(poll_interval)
        finally:
            db.close()

    logger.info("배치 워커 종료")


if __name__ == "__main__":
    sys.path.insert(0, ".")
    main()
