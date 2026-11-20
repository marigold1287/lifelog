from typing import Generic, TypeVar, Type, Sequence
from sqlalchemy.orm import Session, DeclarativeBase
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.orm.interfaces import ExecutableOption
from sqlalchemy import select
from pydantic import BaseModel
from pydantic.main import IncEx
from app.db import safe_commit, safe_flush, NotFoundError

# 任意のモデル・スキーマを受け入れるための型変数
ModelType = TypeVar("ModelType", bound=DeclarativeBase)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)

class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    default_order_by: tuple[str, ...] = ()

    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session

    def _build_order_by(self, order_by: list[str] | None) -> list[ColumnElement]:
        """'name' や '-created_at'(先頭に - で降順)形式の文字列をorder_by句に変換する"""
        clauses = []
        for item in (order_by or self.default_order_by):
            desc = item.startswith("-")
            name = item.lstrip("-")
            column = getattr(self.model, name, None)
            if column is None:
                raise ValueError(f"{name} は {self.model.__name__} に存在しません")
            clauses.append(column.desc() if desc else column.asc())
        return clauses

    def get_all(self, order_by: list[str] | None = None) -> list[ModelType]:
        stmt = select(self.model).order_by(*self._build_order_by(order_by))
        return list(self.session.execute(stmt).scalars().all())

    def get(self, key: int, options: Sequence[ExecutableOption] | None = None) -> ModelType:
        record = self.session.get(self.model, key, options=options)
        if record is None:
            raise NotFoundError("データが見つかりませんでした。IDを確認してください")
        return record

    def create(self, data: CreateSchemaType, exclude: IncEx | None=None) -> ModelType:
        record = self.model(**data.model_dump(exclude=exclude))
        self.session.add(record)
        safe_flush(self.session)
        self.session.refresh(record)
        return record

    def update(self, key: int, data: UpdateSchemaType, exclude: IncEx | None=None) -> ModelType:
        record = self.get(key)
        for field, value in data.model_dump(exclude=exclude).items():
            setattr(record, field, value)
        safe_flush(self.session)
        return record

    def delete(self, key: int) -> None:
        record = self.get(key)
        self.session.delete(record)
        safe_flush(self.session)
