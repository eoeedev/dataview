"""공통 응답/요청 스키마"""
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PagedResponse(BaseModel, Generic[T]):
    """페이징 응답 래퍼"""
    items: list[T]
    total: int
    page: int = 1
    page_size: int = 50


class MessageResponse(BaseModel):
    """단순 메시지 응답"""
    message: str
    success: bool = True
