from app.commons import BaseRouter
from .schemas import CreateSchema, ResponseSchema, UpdateSchema
from .services import get_daily_service


class DailyRouter(BaseRouter[ResponseSchema, ResponseSchema, CreateSchema, UpdateSchema]):
    prefix = "/api/daily"
    response_schema = ResponseSchema
    response_detail_schema = ResponseSchema
    create_schema = CreateSchema
    update_schema = UpdateSchema

router = DailyRouter(get_daily_service).router
