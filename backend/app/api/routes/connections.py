"""Connection Profile CRUD API"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.schemas.connection import (
    ConnectionProfileCreate,
    ConnectionProfileResponse,
    ConnectionProfileUpdate,
)
from app.schemas.common import MessageResponse
from app.services.connection_service import ConnectionService

router = APIRouter(prefix="/api/connections")


@router.get("", response_model=list[ConnectionProfileResponse])
def list_connections(db: Session = Depends(get_db)):
    """접속 정보 목록 반환"""
    svc = ConnectionService(db)
    return svc.list_connections()


@router.post("", response_model=ConnectionProfileResponse, status_code=status.HTTP_201_CREATED)
def create_connection(data: ConnectionProfileCreate, db: Session = Depends(get_db)):
    """새 접속 정보 생성"""
    svc = ConnectionService(db)
    return svc.create_connection(data)


@router.get("/{id}", response_model=ConnectionProfileResponse)
def get_connection(id: str, db: Session = Depends(get_db)):
    """접속 정보 단건 조회"""
    try:
        svc = ConnectionService(db)
        return svc.get_connection(id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/{id}", response_model=ConnectionProfileResponse)
def update_connection(id: str, data: ConnectionProfileUpdate, db: Session = Depends(get_db)):
    """접속 정보 수정"""
    try:
        svc = ConnectionService(db)
        return svc.update_connection(id, data)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{id}/test")
def test_connection(id: str, db: Session = Depends(get_db)):
    """접속 정보로 실제 연결 테스트"""
    try:
        svc = ConnectionService(db)
        return svc.test_connection(id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{id}", response_model=MessageResponse)
def delete_connection(id: str, db: Session = Depends(get_db)):
    """접속 정보 소프트 삭제"""
    try:
        svc = ConnectionService(db)
        svc.delete_connection(id)
        return MessageResponse(message="삭제되었습니다.")
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
