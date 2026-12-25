from fastapi import Depends
from sqlalchemy.orm import Session
from app.commons import BaseService, sync_data_and_records
from app.db import get_session
from .models import Book
from .schemas import BookCreateSchema, BookUpdateSchema
from .repository import BookRepository, ReadingRepository

class BookService(BaseService[Book, BookCreateSchema, BookUpdateSchema]):
    repo: BookRepository

    def __init__(self, repo, reading_repo: ReadingRepository):
        super().__init__(repo)
        self.reading_repo = reading_repo

    def get_all(self):
        return self.repo.get_all_with_properties()

    def create(self, data: BookCreateSchema, work_id: int):
        new_book = self.repo.create(data, {"read_dates"}, work_id=work_id)

        for reading in data.read_dates:
            self.reading_repo.create(reading, book_id=new_book.id)

        return new_book

    def update(self, key, data: BookUpdateSchema):
        book = self.repo.update(key, data, {"read_dates"})

        sync_data_and_records(
            self.reading_repo,
            {"book_id", key},
            data.read_dates,
            book.read_dates
        )

        return book

def get_book_service(session: Session = Depends(get_session)):
    return BookService(BookRepository(session), ReadingRepository(session))

