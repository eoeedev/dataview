"""
도메인 전반에서 사용하는 Enum 정의.
DB 컬럼 타입과 Python 로직 양쪽에서 공유된다.
"""
import enum


class DbType(str, enum.Enum):
    """지원하는 외부 DB 종류"""
    ORACLE = "ORACLE"
    POSTGRESQL = "POSTGRESQL"


class ParamType(str, enum.Enum):
    """SQL 파라미터 타입"""
    STRING = "STRING"
    NUMBER = "NUMBER"
    DATE = "DATE"
    DATETIME = "DATETIME"
    BOOLEAN = "BOOLEAN"
    SELECT = "SELECT"


class RunStatus(str, enum.Enum):
    """배치/조회 실행 상태"""
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class TriggerType(str, enum.Enum):
    """배치 실행 트리거 종류"""
    MANUAL = "MANUAL"
    SCHEDULED = "SCHEDULED"
    RETRY = "RETRY"


class AuditAction(str, enum.Enum):
    """감사 로그 액션 종류"""
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    TEST = "TEST"
    RUN = "RUN"
