from typing import Annotated
from .schemas import CreateSchema, ResponseSchema, UpdateSchema
from .services import get_publisher_service, PublisherRepository
from app.commons import BaseRouter

class PublisherRouter(BaseRouter[ResponseSchema, ResponseSchema, CreateSchema, UpdateSchema]):
    prefix = "/api/publisher"
    response_schema = ResponseSchema
    response_detail_schema = ResponseSchema
    create_schema = CreateSchema
    update_schema = UpdateSchema



router = PublisherRouter(get_publisher_service).router
