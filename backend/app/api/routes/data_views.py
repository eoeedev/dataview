"""DataView CRUD + 조회 실행 API"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, QueryGuardError
from app.db.session import get_db
from app.schemas.common import MessageResponse
from app.schemas.data_view import (
    BulkLoadRequest,
    DataViewCreate,
    DataViewLoadRequest,
    DataViewLoadResponse,
    DataViewResponse,
    DataViewUpdate,
)
from app.services.data_view_service import DataViewService

router = APIRouter(prefix="/api/data-views")


@router.get("", response_model=list[DataViewResponse])
def list_views(db: Session = Depends(get_db)):
    svc = DataViewService(db)
    return svc.list_views()


@router.post("", response_model=DataViewResponse, status_code=status.HTTP_201_CREATED)
def create_view(data: DataViewCreate, db: Session = Depends(get_db)):
    try:
        svc = DataViewService(db)
        return svc.create_view(data)
    except QueryGuardError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{id}", response_model=DataViewResponse)
def get_view(id: str, db: Session = Depends(get_db)):
    try:
        svc = DataViewService(db)
        return svc.get_view(id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/{id}", response_model=DataViewResponse)
def update_view(id: str, data: DataViewUpdate, db: Session = Depends(get_db)):
    try:
        svc = DataViewService(db)
        return svc.update_view(id, data)
    except (NotFoundError, QueryGuardError) as e:
        code = 404 if isinstance(e, NotFoundError) else 422
        raise HTTPException(status_code=code, detail=str(e))


@router.post("/{id}/load", response_model=DataViewLoadResponse)
def load_view(id: str, request: DataViewLoadRequest, db: Session = Depends(get_db)):
    """데이터 뷰를 실행해 결과 행을 반환한다."""
    try:
        svc = DataViewService(db)
        return svc.load_view(id, request)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bulk-load")
def bulk_load(request: BulkLoadRequest, db: Session = Depends(get_db)):
    """
    여러 데이터 뷰를 한 번에 로드한다.
    개별 실패가 전체를 중단하지 않는다.
    동시 실행 수는 request.concurrency로 제한한다.
    """
    import concurrent.futures
    import json

    svc = DataViewService(db)
    results = []

    def load_one(item):
        view_id = item.get("view_id")
        params = item.get("params", {})
        row_limit = item.get("row_limit")
        try:
            resp = svc.load_view(view_id, DataViewLoadRequest(params=params, row_limit=row_limit))
            return {"view_id": view_id, "success": True, "data": resp.model_dump()}
        except Exception as e:
            return {"view_id": view_id, "success": False, "error": str(e)}

    with concurrent.futures.ThreadPoolExecutor(max_workers=request.concurrency) as executor:
        futures = {executor.submit(load_one, item): item for item in request.items}
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    return {"results": results}


@router.get("/{id}/history")
def get_view_history(id: str, limit: int = 50, db: Session = Depends(get_db)):
    try:
        svc = DataViewService(db)
        return svc.get_history(id, limit)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{id}", response_model=MessageResponse)
def delete_view(id: str, db: Session = Depends(get_db)):
    try:
        svc = DataViewService(db)
        svc.delete_view(id)
        return MessageResponse(message="삭제되었습니다.")
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
