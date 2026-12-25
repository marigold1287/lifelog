from typing import NoReturn
from sqlalchemy.orm import selectinload, joinedload
from sqlalchemy import select
from .schemas import CreateSchema, UpdateSchema, WorkAuthorCreateSchema, WorkAuthorUpdateSchema
from .models import Work, WorkAuthor
from app.book.book.models import Book
from app.book.publisher.models import Label
from app.commons import BaseRepository

class WorkAuthorRepository(BaseRepository[WorkAuthor, WorkAuthorCreateSchema, WorkAuthorUpdateSchema]):
    model = WorkAuthor

    def get(self) -> NoReturn:
        raise NotImplementedError("getメソッドは使えません")

    def update(self) -> NoReturn:
        raise NotImplementedError("updateメソッドは使えません")

class WorkRepository(BaseRepository[Work, CreateSchema, UpdateSchema]):
    model = Work

    _base_query = select(Work).options(
        selectinload(Work.work_authors)
            .joinedload(WorkAuthor.author),
        joinedload(Work.label)
            .joinedload(Label.publisher)
    )

    def get_all_with_properties(self):
        return self.session.execute(
            self._base_query
        ).scalars().all()

    def get_all_with_books(self):
        return self.session.execute(
            self._base_query.options(selectinload(Work.books).selectinload(Book.read_dates))
        ).scalars().all()

    def get_with_books(self, key: int):
        work = self.session.execute(
            self._base_query
            .options(selectinload(Work.books).selectinload(Book.read_dates))
            .where(Work.id == key)
        ).scalars().first()

        if work is None:
            self._raise_not_found_error()

        return work

    def get_author_works(self, author_id: int):
        return self.session.execute(
            self._base_query
            .join(WorkAuthor, WorkAuthor.work_id == Work.id)
            .where(WorkAuthor.author_id == author_id)
        ).scalars().all()

    def get_publisher_works(self, publisher_id: int):
        return self.session.execute(
            select(Work)
            .join(Label, Work.label_id == Label.id)
            .where(Label.publisher_id == publisher_id)
        ).scalars().all()
