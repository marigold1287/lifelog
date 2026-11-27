from typing import Generic, TypeVar, Type, Callable, NoReturn, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, DeclarativeBase
from sqlalchemy.sql.elements import UnaryExpression
from sqlalchemy.orm.interfaces import ORMOption
from sqlalchemy import select
from pydantic import BaseModel
from pydantic.main import IncEx
from app.db import safe_commit, safe_flush, NotFoundError

# 任意のモデル・スキーマを受け入れるための型変数
ModelType = TypeVar("ModelType", bound=DeclarativeBase)
ResponseSchemaType = TypeVar("ResponseSchemaType", bound=BaseModel)
ResponseDetailSchemaType = TypeVar("ResponseDetailSchemaType", bound=BaseModel)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)

class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    default_order_by: tuple[UnaryExpression, ...] = tuple()

    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session

    def _raise_not_found_error(self) -> NoReturn:
        raise NotFoundError("データが見つかりませんでした。IDを確認してください")

    def get_all(self) -> list[ModelType]:
        return self._get_list()

    def _get_list(self, *options: ORMOption) -> list[ModelType]:
        stmt = select(self.model).options(*options).order_by(*self.default_order_by)
        return list(self.session.execute(stmt).scalars().all())

    
    def _get_with(self, key: int, *options: ORMOption) -> ModelType:
        record = self.session.get(self.model, key, options=options)
        if record is None:
            self._raise_not_found_error()
        return record

    def get(self, key: int) -> ModelType:
        return self._get_with(key)

    def create(self, data: CreateSchemaType, exclude: IncEx | None=None, **extra: Any) -> ModelType:
        record = self.model(**data.model_dump(exclude=exclude), **extra)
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


class BaseService(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, repo: BaseRepository[ModelType, CreateSchemaType, UpdateSchemaType]):
        self.repo = repo

    def get(self, key: int) -> ModelType:
        return self.repo.get(key)

    def get_all(self) -> list[ModelType]:
        return self.repo.get_all()

    def create(self, data: CreateSchemaType) -> ModelType:
        return self.repo.create(data)

    def update(self, key: int, data: UpdateSchemaType) -> ModelType:
        return self.repo.update(key, data)

    def delete(self, key: int) -> None:
        self.repo.delete(key)


class BaseRouter(Generic[ResponseSchemaType, ResponseDetailSchemaType, CreateSchemaType, UpdateSchemaType]):
    prefix: str = ""
    response_schema: type[ResponseSchemaType]
    response_detail_schema: type[ResponseDetailSchemaType]
    create_schema: type[CreateSchemaType]
    update_schema: type[UpdateSchemaType]

    def __init__(self, get_service: Callable[..., BaseService]):
        self.router = APIRouter(prefix=self.prefix)
        response = self.response_schema
        response_detail = self.response_detail_schema
        create_schema = self.create_schema
        update_schema = self.update_schema

        

        @self.router.get("/", response_model=list[response])
        def get_all(service: BaseService = Depends(get_service)):
            return service.get_all()

        @self.router.get("/{key}", response_model=response_detail)
        def get(key: int, service: BaseService = Depends(get_service)):
            return service.get(key)

        @self.router.post("/", response_model=response_detail, status_code=201)
        def create(data: create_schema, service: BaseService = Depends(get_service)):  # type: ignore[reportInvalidTypeForm]
            return service.create(data)

        @self.router.put("/{key}", response_model=response_detail)
        def update(key: int, data: update_schema, service: BaseService = Depends(get_service)):  # type: ignore[reportInvalidTypeForm]
            return service.update(key, data)

        @self.router.delete("/{key}", status_code=204)
        def delete(key: int, service: BaseService = Depends(get_service)):
            service.delete(key)