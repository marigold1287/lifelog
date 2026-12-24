
from sqlalchemy.orm import selectinload, joinedload
from sqlalchemy import select, func
from .models import Book, BookReading
from .schemas import BookCreateSchema, BookUpdateSchema, ReadDateCreateSchema, ReadDateUpdateSchema
from app.book.publisher.models import  Label
from app.book.work.models import Work, WorkAuthor
from app.book.publisher import Label
from app.commons import BaseRepository

class BookRepository(BaseRepository[Book, BookCreateSchema, BookUpdateSchema]):
    model = Book

    def get_all_with_properties(self):
        return super()._get_list(
            joinedload(Book.work)
                .selectinload(Work.work_authors)
                .joinedload(WorkAuthor.author),
            joinedload(Book.work)
                .joinedload(Work.label, innerjoin=True)
                .joinedload(Label.publisher, innerjoin=True),
            selectinload(Book.read_dates)
        )

class ReadingRepository(BaseRepository[BookReading, ReadDateCreateSchema, ReadDateUpdateSchema]):
    model = BookReading




