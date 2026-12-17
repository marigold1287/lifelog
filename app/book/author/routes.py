from fastapi import APIRouter
from typing import Annotated
from .schemas import CreateSchema, ResponseSchema, UpdateSchema
from app.book.work.schemas import to_response_schema as to_work_response_schema, ResponseSchema as WorkResponseSchema
from .services import get_author_service, AuthorService
from app.commons import BaseRouter

router = APIRouter(prefix="/api/author")


class AuthorRouter(BaseRouter[ResponseSchema, ResponseSchema, CreateSchema, UpdateSchema]):
    prefix = "/api/author"
    response_schema = ResponseSchema
    response_detail_schema = ResponseSchema
    create_schema = CreateSchema
    update_schema = UpdateSchema

    def _register_extra_routes(self, dep) -> None:
        @self.router.get("/{key}/works", response_model=list[WorkResponseSchema])
        def get_works(key: int, service: Annotated[AuthorService, dep]):
            return [
                to_work_response_schema(w)
                for w in service.get_author_works(key)
            ]


router = AuthorRouter(get_author_service).router

