"""
쿼리 결과를 Python dict 형태로 변환하는 유틸리티.
컬럼명과 값의 타입을 JSON 직렬화 가능하게 변환한다.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy.engine import CursorResult


def map_result(result: CursorResult) -> tuple[list[str], list[dict]]:
    """
    SQLAlchemy CursorResult를 (컬럼명 목록, 행 목록)으로 변환한다.
    모든 값은 JSON 직렬화 가능한 타입으로 변환된다.
    """
    columns = list(result.keys())
    rows = []

    for row in result:
        mapped = {}
        for col, val in zip(columns, row):
            mapped[col] = _serialize_value(val)
        rows.append(mapped)

    return columns, rows


def _serialize_value(value):
    """
    DB에서 받은 값을 JSON 직렬화 가능한 타입으로 변환한다.
    """
    if value is None:
        return None
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        # 정수 여부 확인 후 변환
        return int(value) if value == value.to_integral_value() else float(value)
    if isinstance(value, (bytes, bytearray)):
        return value.hex()
    return value
