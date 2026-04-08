"""
SQLAlchemy DeclarativeBase 및 공통 MetaData 정의.
모든 ORM 모델은 여기서 Base를 상속한다.
"""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
