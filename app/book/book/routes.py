from fastapi import APIRouter, Depends
from .schemas import ListSchema, to_response_schema
from .services import get_book_service, BookService

router = APIRouter(prefix="/api/book")

# ブックリストというよりは読書記録リストが返される。
@router.get("", response_model=list[ListSchema])
def get_all(service: BookService = Depends(get_book_service)):
    books = service.get_all()

    return [
        record
        for book in books
        for record in to_response_schema(book)
    ]