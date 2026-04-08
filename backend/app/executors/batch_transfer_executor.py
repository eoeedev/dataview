"""
배치 데이터 이관 실행기.
Source DB에서 chunk 단위로 읽어 Target DB에 INSERT/UPSERT한다.

핵심 원칙:
- Source SQL: QueryGuard의 validate_select_sql 통과 필수
- Target SQL: QueryGuard의 validate_target_sql 통과 필수
- chunk 단위 처리로 메모리 효율화
- 각 chunk의 에러는 기록 후 계속 진행
"""
from collections.abc import Generator

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.core.logging import get_logger
from app.executors.engine_registry import get_engine_for_profile
from app.executors.query_guard import validate_select_sql, validate_target_sql

logger = get_logger(__name__)


def _fetch_chunks(engine: Engine, sql: str, params: dict, fetch_size: int) -> Generator:
    """
    Source DB에서 데이터를 fetch_size 단위로 청크 반환하는 제너레이터.
    메모리를 절약하기 위해 스트리밍 방식으로 읽는다.
    """
    with engine.connect() as conn:
        result = conn.execution_options(stream_results=True).execute(
            text(sql), params
        )
        columns = list(result.keys())
        while True:
            rows = result.fetchmany(fetch_size)
            if not rows:
                break
            yield columns, [dict(zip(columns, row)) for row in rows]


def execute_transfer(
    source_profile,
    target_profile,
    source_sql: str,
    target_sql: str,
    params: dict,
    fetch_size: int = 1000,
    chunk_size: int = 500,
) -> tuple[int, int, list[str]]:
    """
    Source DB → Target DB 데이터 이관을 실행한다.

    Args:
        source_profile: Source ConnectionProfile
        target_profile: Target ConnectionProfile
        source_sql: SELECT SQL (named parameter 방식)
        target_sql: INSERT/MERGE SQL (named parameter 방식)
        params: SQL 파라미터 (source/target 공통)
        fetch_size: Source에서 한 번에 읽을 행 수
        chunk_size: Target에 한 번에 쓸 행 수

    Returns:
        (read_count, write_count, error_messages)
    """
    # QueryGuard 검증
    validate_select_sql(source_sql)
    validate_target_sql(target_sql)

    source_engine = get_engine_for_profile(source_profile)
    target_engine = get_engine_for_profile(target_profile)

    read_count = 0
    write_count = 0
    errors: list[str] = []

    logger.info(
        f"배치 이관 시작: {source_profile.name} → {target_profile.name}"
    )

    for columns, chunk_rows in _fetch_chunks(source_engine, source_sql, params, fetch_size):
        read_count += len(chunk_rows)

        # chunk 단위로 target에 씀
        for i in range(0, len(chunk_rows), chunk_size):
            sub_chunk = chunk_rows[i : i + chunk_size]
            try:
                with target_engine.begin() as conn:
                    conn.execute(text(target_sql), sub_chunk)
                write_count += len(sub_chunk)
            except Exception as e:
                err_msg = f"chunk 쓰기 실패 (offset={read_count - len(chunk_rows) + i}): {e}"
                logger.error(err_msg)
                errors.append(err_msg[:500])

    logger.info(
        f"배치 이관 완료: read={read_count}, write={write_count}, errors={len(errors)}"
    )
    return read_count, write_count, errors
