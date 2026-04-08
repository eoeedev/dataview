"""
FastAPI 애플리케이션 진입점.

lifespan 기반 초기화 구조를 사용하며,
스케줄러/워커는 별도 프로세스로 분리되어 있다.
이 파일에서 scheduler loop를 실행하지 않는다.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import include_routers
from app.core.exceptions import (
    AppBaseError,
    BatchAlreadyRunningError,
    NotFoundError,
    QueryGuardError,
    ValidationError,
)
from app.core.logging import get_logger, setup_logging
from app.db.session import check_db_connection, get_engine

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    앱 시작/종료 시 공유 자원을 초기화/정리한다.
    - 시작: 로깅, DB 엔진 초기화, 연결 확인
    - 종료: DB 엔진 dispose
    """
    setup_logging()
    logger.info("API 서버 시작 중...")

    # DB 엔진 초기화 (사전 점검)
    engine = get_engine()
    if check_db_connection():
        logger.info("메타 DB 연결 확인 완료")
    else:
        logger.warning("메타 DB 연결 실패 — 일부 기능이 동작하지 않을 수 있습니다.")

    yield  # 앱 실행 중

    # 종료 시 정리
    engine.dispose()
    logger.info("API 서버 종료")


def create_app() -> FastAPI:
    """FastAPI 앱 팩토리 함수"""
    app = FastAPI(
        title="Dev Batch Proj API",
        description="FastAPI + AG Grid Enterprise 기반 데이터 조회/배치 관리 API",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS (로컬 개발용 - 프로덕션에서는 origins를 제한해야 함)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 개발 환경 — 프로덕션에서는 실제 도메인으로 제한
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 공통 예외 핸들러 등록
    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(QueryGuardError)
    async def query_guard_handler(request: Request, exc: QueryGuardError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(BatchAlreadyRunningError)
    async def batch_running_handler(request: Request, exc: BatchAlreadyRunningError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(ValidationError)
    async def validation_handler(request: Request, exc: ValidationError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(AppBaseError)
    async def app_base_handler(request: Request, exc: AppBaseError):
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    # 라우터 등록
    include_routers(app)

    return app


app = create_app()
