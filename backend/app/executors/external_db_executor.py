"""
외부 DB (Oracle/PostgreSQL) SQL 실행 전담 레이어.

핵심 원칙:
- 메타 DB 세션과 완전히 분리
- QueryGuard를 통과한 SQL만 실행
- named parameter(:param_name) 방식만 사용
- 문자열 보간 절대 금지
"""
import time

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.core.exceptions import ConnectionError as AppConnectionError
from app.core.logging import get_logger
from app.executors.engine_registry import get_engine_for_profile
from app.executors.query_guard import validate_select_sql
from app.executors.result_mapper import map_result

logger = get_logger(__name__)


def test_connection(profile) -> tuple[bool, str]:
    """
    접속 정보가 유효한지 테스트한다.
    성공 여부와 메시지를 반환한다. 비밀번호 등 민감 정보는 메시지에 포함하지 않는다.
    """
    try:
        engine = get_engine_for_profile(profile, cache=False)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        engine.dispose()
        return True, "연결 성공"
    except Exception as e:
        # 에러 메시지에서 비밀번호 등 시크릿이 노출되지 않도록 안전한 메시지만 반환
        safe_msg = _safe_error_message(str(e))
        logger.warning(f"연결 테스트 실패 ({profile.name}): {safe_msg}")
        return False, safe_msg


def execute_select(
    profile,
    sql: str,
    params: dict,
    row_limit: int = 1000,
) -> tuple[list[str], list[dict], int]:
    """
    외부 DB에서 SELECT를 실행하고 결과를 반환한다.

    Args:
        profile: ConnectionProfile 모델 인스턴스
        sql: QueryGuard 검증을 통과한 SELECT SQL (named parameter 방식)
        params: SQL 파라미터 dict
        row_limit: 최대 반환 행 수

    Returns:
        (columns, rows, duration_ms)
    """
    # QueryGuard 재검증 (서비스 레이어에서도 검증하지만 이중 방어)
    validate_select_sql(sql)

    engine: Engine = get_engine_for_profile(profile)
    start_ms = int(time.time() * 1000)

    try:
        with engine.connect() as conn:
            result = conn.execute(
                text(sql),
                params,
            )
            columns, rows = map_result(result)
            # row_limit 초과 시 잘라냄
            rows = rows[:row_limit]

        duration_ms = int(time.time() * 1000) - start_ms
        logger.info(
            f"SELECT 실행 완료: {profile.name}, "
            f"{len(rows)}행, {duration_ms}ms"
        )
        return columns, rows, duration_ms

    except Exception as e:
        duration_ms = int(time.time() * 1000) - start_ms
        logger.error(f"SELECT 실행 실패 ({profile.name}): {e}")
        raise AppConnectionError(f"쿼리 실행 실패: {_safe_error_message(str(e))}") from e


def _safe_error_message(raw: str) -> str:
    """에러 메시지에서 패스워드, 인증 정보 등을 제거한 안전한 메시지를 반환한다."""
    # 접속 URL에서 password 부분을 마스킹
    import re
    cleaned = re.sub(r"://[^:]+:[^@]+@", "://*:*@", raw)
    # 길이 제한
    return cleaned[:500]
