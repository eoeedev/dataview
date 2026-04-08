"""
워커 폴러: QUEUED 상태의 BatchJobRun을 가져와 처리한다.
한 번에 하나의 런만 처리하며, 실제 이관은 batch_transfer_executor에 위임한다.
"""
import json

from sqlalchemy.orm import Session

from app.core.enums import RunStatus
from app.core.logging import get_logger
from app.executors.batch_transfer_executor import execute_transfer
from app.repositories.batch_job_repo import BatchJobRepo
from app.repositories.batch_run_repo import BatchRunRepo
from app.repositories.connection_profile_repo import ConnectionProfileRepo

logger = get_logger(__name__)


def process_one_run(db: Session) -> bool:
    """
    QUEUED 런 1개를 가져와 처리한다.
    처리된 런이 있으면 True, 없으면 False를 반환한다.
    """
    run_repo = BatchRunRepo(db)
    job_repo = BatchJobRepo(db)
    conn_repo = ConnectionProfileRepo(db)

    # QUEUED 런을 1개 가져옴 (FIFO 순서)
    queued = run_repo.get_queued_runs(limit=1)
    if not queued:
        return False

    run = queued[0]
    job = job_repo.get_by_id(run.batch_job_id)

    if not job:
        logger.warning(f"BatchJob 없음: {run.batch_job_id} — 런 FAILED 처리")
        run_repo.mark_failed(run, "BatchJob 정의를 찾을 수 없습니다.")
        db.commit()
        return True

    # RUNNING 상태로 전환
    run_repo.mark_running(run)
    db.commit()
    logger.info(f"배치 실행 시작: run={run.id}, job={job.name}")

    # 파라미터 파싱
    params = {}
    if run.parameter_json:
        try:
            params = json.loads(run.parameter_json)
        except Exception:
            pass

    try:
        # Source/Target Connection 조회
        src_conn = conn_repo.get_active_by_id(job.source_connection_profile_id)
        tgt_conn = conn_repo.get_active_by_id(job.target_connection_profile_id)

        if not src_conn or not tgt_conn:
            raise ValueError("Source 또는 Target ConnectionProfile을 찾을 수 없습니다.")

        # 실제 데이터 이관 실행
        read_count, write_count, errors = execute_transfer(
            source_profile=src_conn,
            target_profile=tgt_conn,
            source_sql=job.source_sql,
            target_sql=job.target_sql,
            params=params,
            fetch_size=job.fetch_size,
            chunk_size=job.chunk_size,
        )

        # 에러 상세 저장
        for err_msg in errors:
            run_repo.add_error(run.id, err_msg)

        if errors and write_count == 0:
            # 모든 건이 실패
            run_repo.mark_failed(run, f"{len(errors)}건 실패", error_count=len(errors))
        else:
            run_repo.mark_success(run, read_count, write_count)
            if errors:
                # 일부 성공
                run.error_count = len(errors)
                run.error_summary = f"{len(errors)}건 부분 실패"

        db.commit()
        logger.info(
            f"배치 완료: run={run.id}, read={read_count}, "
            f"write={write_count}, errors={len(errors)}"
        )

    except Exception as e:
        logger.error(f"배치 실행 오류: run={run.id}, error={e}")
        try:
            run_repo.mark_failed(run, str(e)[:1000])
            db.commit()
        except Exception as commit_err:
            logger.error(f"FAILED 상태 저장 실패: {commit_err}")
            db.rollback()

    return True
