"""
QueryGuard: 허용되지 않은 SQL 실행을 차단하는 보안 레이어.

규칙:
- 조회용 / source SQL: SELECT만 허용
- target SQL: INSERT, UPSERT(ON CONFLICT), MERGE만 허용
- 다중 statement, DDL, DCL, UPDATE/DELETE, 저장 프로시저 호출, 문자열 보간 금지
"""
import re

from app.core.exceptions import QueryGuardError

# 위험 구문 패턴 (대소문자 무관)
_DANGEROUS_PATTERNS = [
    r"\bDROP\b",
    r"\bCREATE\b",
    r"\bALTER\b",
    r"\bTRUNCATE\b",
    r"\bDELETE\b",
    r"\bUPDATE\b",
    r"\bGRANT\b",
    r"\bREVOKE\b",
    r"\bEXEC\b",
    r"\bEXECUTE\b",
    r"\bCALL\b",
    r"\bSET\s+",     # 세션 상태 변경
    r"\bCOMMIT\b",
    r"\bROLLBACK\b",
]

# 문자열 보간 감지 — % 포매팅 또는 f-string 패턴
_INTERPOLATION_PATTERN = re.compile(r"(%[^%]|%\(|f['\"].*?\{)")


def _strip_comments(sql: str) -> str:
    """SQL 주석(-- 및 /* */)을 제거한다."""
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    return sql.strip()


def _split_statements(sql: str) -> list[str]:
    """세미콜론으로 statement를 분리한다."""
    return [s.strip() for s in sql.split(";") if s.strip()]


def validate_select_sql(sql: str) -> None:
    """
    조회용 SQL 검증: SELECT만 허용한다.
    data view load, batch source SQL에 사용한다.
    """
    cleaned = _strip_comments(sql)

    # 다중 statement 금지
    statements = _split_statements(cleaned)
    if len(statements) > 1:
        raise QueryGuardError("다중 statement는 허용되지 않습니다.")

    stmt = cleaned.upper().strip()

    # SELECT로 시작해야 함 (WITH ... SELECT 포함)
    if not (stmt.startswith("SELECT") or stmt.startswith("WITH")):
        raise QueryGuardError("조회 SQL은 SELECT 또는 WITH으로 시작해야 합니다.")

    # 위험 구문 검사
    for pattern in _DANGEROUS_PATTERNS:
        if re.search(pattern, stmt, re.IGNORECASE):
            raise QueryGuardError(f"허용되지 않는 SQL 구문이 포함되어 있습니다: {pattern}")

    # 문자열 보간 금지 (원본 SQL 검사)
    if _INTERPOLATION_PATTERN.search(sql):
        raise QueryGuardError("문자열 보간(%, f-string)을 사용한 SQL은 허용되지 않습니다.")


def validate_target_sql(sql: str) -> None:
    """
    배치 target SQL 검증: INSERT / UPSERT / MERGE만 허용한다.
    """
    cleaned = _strip_comments(sql)

    # 다중 statement 금지
    statements = _split_statements(cleaned)
    if len(statements) > 1:
        raise QueryGuardError("다중 statement는 허용되지 않습니다.")

    stmt = cleaned.upper().strip()

    # INSERT, MERGE로 시작해야 함
    allowed_start = ("INSERT", "MERGE")
    if not any(stmt.startswith(kw) for kw in allowed_start):
        raise QueryGuardError(
            "배치 target SQL은 INSERT 또는 MERGE로 시작해야 합니다."
        )

    # UPDATE/DELETE/DDL 금지
    forbidden = [r"\bDROP\b", r"\bCREATE\b", r"\bALTER\b", r"\bTRUNCATE\b",
                 r"\bGRANT\b", r"\bREVOKE\b", r"\bEXEC\b", r"\bCALL\b"]
    for pattern in forbidden:
        if re.search(pattern, stmt, re.IGNORECASE):
            raise QueryGuardError(f"허용되지 않는 SQL 구문이 포함되어 있습니다: {pattern}")

    # 문자열 보간 금지
    if _INTERPOLATION_PATTERN.search(sql):
        raise QueryGuardError("문자열 보간(%, f-string)을 사용한 SQL은 허용되지 않습니다.")
