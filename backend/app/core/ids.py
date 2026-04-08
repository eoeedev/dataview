"""
ID 생성 유틸리티.
UUID4를 기본으로 사용한다.
"""
import uuid


def new_id() -> str:
    """새로운 UUID4 문자열 반환"""
    return str(uuid.uuid4())
