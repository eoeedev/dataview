"""
도메인 예외 클래스 정의.
각 레이어는 이 예외를 발생시키고, FastAPI exception handler가 적절한 HTTP 응답으로 변환한다.
"""


class AppBaseError(Exception):
    """앱 전체 기반 예외"""
    pass


class NotFoundError(AppBaseError):
    """리소스를 찾을 수 없을 때"""
    def __init__(self, resource: str, id: str):
        super().__init__(f"{resource} not found: {id}")
        self.resource = resource
        self.id = id


class ValidationError(AppBaseError):
    """입력값 검증 실패"""
    pass


class QueryGuardError(AppBaseError):
    """QueryGuard 검증 실패 — 허용되지 않은 SQL"""
    pass


class ConnectionError(AppBaseError):
    """외부 DB 연결 실패"""
    pass


class BatchAlreadyRunningError(AppBaseError):
    """이미 실행 중인 배치를 중복 실행 시도"""
    pass
