from .schemas import CreateSchema, ResponseSchema, UpdateSchema
from .services import get_author_service
from app.commons import BaseRouter

class AuthorRouter(BaseRouter[ResponseSchema, ResponseSchema, CreateSchema, UpdateSchema]):
    prefix = "/api/author"
    response_schema = ResponseSchema
    response_detail_schema = ResponseSchema
    create_schema = CreateSchema
    update_schema = UpdateSchema

router = AuthorRouter(get_author_service).router

