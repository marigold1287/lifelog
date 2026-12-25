from typing import  Annotated, Callable, NoReturn, Any, Protocol
from collections.abc import Iterable, Mapping
from fastapi import APIRouter, Depends
from sqlalchemy import ColumnExpressionArgument
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import UnaryExpression
from sqlalchemy.orm.interfaces import ORMOption
from sqlalchemy import select
from pydantic import BaseModel
from pydantic.main import IncEx
from app.db import safe_flush, NotFoundError

class HasId(Protocol):
    @property
    def id(self) -> int: ...

class HasOptionalId(Protocol):
    @property
    def id(self) -> int | None: ...

def create_id_model_mapper[T: HasOptionalId](models: Iterable[T], condition: Callable[[T], bool] | None = None) -> dict[int, T]:
    return {
        model.id: model 
        for model in models 
        if model.id is not None 
        and (condition is None or condition(model))
    }


class BaseRepository[ModelType, CreateSchemaType: BaseModel, UpdateSchemaType: BaseModel]:
    model: type[ModelType]
    default_order_by: tuple[UnaryExpression, ...] = tuple()

    def __init__(self, session: Session):
        self.session = session

    def _raise_not_found_error(self) -> NoReturn:
        raise NotFoundError("データが見つかりませんでした。IDを確認してください")

    def get_all(self) -> list[ModelType]:
        return self._get_list()

    def _get_list(self, *options: ORMOption, whereclauses: list[ColumnExpressionArgument[bool]] | None = None) -> list[ModelType]:
        stmt = select(self.model).options(*options).order_by(*self.default_order_by)
        if whereclauses:
            stmt = stmt.where(*whereclauses)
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

    def delete(self, key_or_model: int | ModelType) -> None:
        if isinstance(key_or_model, int):
            record = self.get(key_or_model)
        elif isinstance(key_or_model, self.model):
            record = key_or_model
        else:
            raise TypeError(
                f"key_or_model must be int or {self.model.__name__}, "
                f"got {type(key_or_model).__name__}"
            )

        self.session.delete(record)
        safe_flush(self.session)


class BaseService[ModelType, CreateSchemaType, UpdateSchemaType]:
    def __init__(self, repo: BaseRepository[ModelType, CreateSchemaType, UpdateSchemaType]):
        self.repo = repo

    def get(self, key: int) -> ModelType:
        return self.repo.get(key)

    def get_all(self) -> list[ModelType]:
        return self.repo.get_all()

    def create(self, data: CreateSchemaType, exclude: IncEx | None=None, **extra: Any) -> ModelType:
        return self.repo.create(data, exclude, **extra)

    def update(self, key: int, data: UpdateSchemaType) -> ModelType:
        return self.repo.update(key, data)

    def delete(self, key: int) -> None:
        self.repo.delete(key)

AnyService = BaseService[Any, Any, Any]

class BaseRouter[
    ResponseSchemaType: BaseModel,
    ResponseDetailSchemaType: BaseModel,
    CreateSchemaType: BaseModel,
    UpdateSchemaType: BaseModel,
]:
    prefix: str = ""
    response_schema: type[ResponseSchemaType]
    response_detail_schema: type[ResponseDetailSchemaType]
    create_schema: type[CreateSchemaType]
    update_schema: type[UpdateSchemaType]

    def _register_extra_routes(self, dep) -> None:
        pass  # サブクラスで上書き

    def to_response_schema(self, obj: Any) -> Any:
        return obj

    def to_detail_schema(self, obj: Any) -> Any:
        return obj


    def __init__(self, get_service: Callable[..., AnyService]):
        self.router = APIRouter(prefix=self.prefix)
        response = self.response_schema
        response_detail = self.response_detail_schema
        create_schema = self.create_schema
        update_schema = self.update_schema

        dep = Depends(get_service)

        self._register_extra_routes(dep)

        @self.router.get("", response_model=list[response])
        def get_all(service: Annotated[AnyService, dep]):
            return [self.to_response_schema(obj) for obj in service.get_all()]

        @self.router.get("/{key}", response_model=response_detail)
        def get(key: int, service: Annotated[AnyService, dep]):
            return self.to_detail_schema(service.get(key))

        @self.router.post("", response_model=response_detail, status_code=201)
        def create(data: create_schema, service: Annotated[AnyService, dep]):  # pyright: ignore[reportInvalidTypeForm]
            return self.to_detail_schema(service.create(data))

        @self.router.put("/{key}", response_model=response_detail)
        def update(key: int, data: update_schema, service: Annotated[AnyService, dep]): # pyright: ignore[reportInvalidTypeForm]
            return self.to_detail_schema(service.update(key, data))

        @self.router.delete("/{key}", status_code=204)
        def delete(key: int, service: Annotated[AnyService, dep]):
            service.delete(key)



def sync_data_and_records[D: HasOptionalId](
    repo: BaseService[Any, D, D] | BaseRepository[Any, D, D],
    parent_keys: Mapping[str, int],
    incoming: Iterable[D],
    existing: Iterable[HasId],
) -> None:
    existing_ids = create_id_model_mapper(existing)
    to_create: list[D] = []
    to_update: dict[int, D] = {}

    for data in incoming:
        if data.id is None:
            to_create.append(data)
        elif data.id in to_update:
            raise ValueError(f"IDが重複しています: {data.id}")
        else:
            to_update[data.id] = data

    if unknown := to_update.keys() - existing_ids:
        raise NotFoundError(f"この親に属さないデータが含まれています: {unknown}")

    for id_ in existing_ids - to_update.keys():
        repo.delete(id_)
    for id_, data in to_update.items():
        repo.update(id_, data)
    for data in to_create:
        repo.create(data, **parent_keys)