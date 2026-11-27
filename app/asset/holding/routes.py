from typing import Annotated, Callable
from fastapi import Depends
from .schemas import ResponseSchema, InputSchema, ResponseDetailSchema, EntrySchema
from .services import HoldingService, get_holding_service
from .repository import HoldingRepository, get_holding_repository
from app.commons import BaseRouter

HoldingRepo = Annotated[HoldingRepository, Depends(get_holding_repository)]

class HoldingRouter(BaseRouter[ResponseSchema, ResponseDetailSchema, InputSchema, InputSchema]):
    prefix = "/api/holding"
    response_schema = ResponseSchema
    response_detail_schema = ResponseDetailSchema
    create_schema = InputSchema
    update_schema = InputSchema

    def __init__(self, get_service: Callable[..., HoldingService]):
        super().__init__(get_service)

        @self.router.get("/{key}/summary", response_model=list[EntrySchema])
        def get_accounts_summary(
            key: int,
            service: HoldingService = Depends(get_service),
        ):
            return service.get_accounts_summary(key)

router = HoldingRouter(get_holding_service).router 
