from typing import Annotated
from .schemas import ResponseSchema, CreateSchema, UpdateSchema, ItemSchema, to_response_schema, to_input_schema
from .services import get_work_service, WorkService
from app.commons import BaseRouter


class WorkRouter(BaseRouter[ResponseSchema, ItemSchema, CreateSchema, UpdateSchema]):
    prefix = "/api/work"
    response_schema = ResponseSchema
    response_detail_schema = ItemSchema
    create_schema = CreateSchema
    update_schema = UpdateSchema

    def to_response_schema(self, obj):
        return to_response_schema(obj)

    def to_detail_schema(self, obj):
        return to_input_schema(obj)

    def _register_extra_routes(self, dep):
        @self.router.get("/author/{author_id}", response_model=list[ResponseSchema])
        def get_author_works(author_id: int, service: Annotated[WorkService, dep]):
            works = service.get_author_works(author_id)

            return [
                self.to_response_schema(work)
                for work in works
            ]
        
        @self.router.get("/publisher/{publisher_id}", response_model=list[ResponseSchema])
        def get_publisher_works(publisher_id: int, service: Annotated[WorkService, dep]):
            works = service.get_publisher_works(publisher_id)

            return [
                self.to_response_schema(work)
                for work in works
            ]
    
router = WorkRouter(get_work_service).router
