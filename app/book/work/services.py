from sqlalchemy.orm import Session
from fastapi import Depends
from app.commons import BaseService, sync_data_and_records
from app.db import get_session
from .models import Work
from .schemas import CreateSchema ,UpdateSchema, WorkAuthorCreateSchema
from .repository import WorkRepository, WorkAuthorRepository
from app.book.author.schemas import CreateSchema as AuthorCreate
from app.book.publisher.models import Publisher
from app.book.publisher.schemas import CreateSchema as PublisherCreateSchema, LabelCreate
from app.book.publisher.repository import PublisherRepository, LabelRepository
from app.book.author.repository import AuthorRepository
from app.book.book.services import get_book_service, BookService

class WorkService(BaseService[Work, CreateSchema, UpdateSchema]):
    repo: WorkRepository

    def __init__(
        self, 
        repo: WorkRepository,
        publisher_repo: PublisherRepository,
        label_repo: LabelRepository,
        author_repo: AuthorRepository,
        work_author_repo: WorkAuthorRepository,
        book_service: BookService,
    ):
        super().__init__(repo)
        self.publisher_repo = publisher_repo
        self.label_repo = label_repo
        self.author_repo = author_repo
        self.work_author_repo = work_author_repo
        self.book_service = book_service

    def _create_or_get_publisher(self, publisher_id: int | None, publisher_name: str):
        if publisher_id is None:
            # 辞書型のデータが送られてきたらサービス側でスキーマに直しても良いかもしれない
            publisher = self.publisher_repo.create(
                PublisherCreateSchema(
                    name=publisher_name,
                ),
            )
        else:
            publisher = self.publisher_repo.get(publisher_id)

        return publisher

    def _create_or_get_label(self, publisher: Publisher, label_id: int | None, label_name: str):
        if label_id is None:
            label = self.label_repo.create(
                LabelCreate(
                    name=label_name,
                ),
                publisher_id=publisher.id
            )
        else:
            label = self.label_repo.get(label_id)

        return label
    
    def _create_or_get_author(self, author_id: int | None, author_name: str):
        if author_id is None:
            author = self.author_repo.create(
                AuthorCreate(
                    name=author_name,
                ),
            )
        else:
            author = self.author_repo.get(author_id)

        return author

    def create(self, data: CreateSchema) -> Work:
        publisher = self._create_or_get_publisher(data.publisher_id, data.publisher)
        label = self._create_or_get_label(publisher, data.label_id, data.label)
        data.label_id = label.id

        work = self.repo.create(
            data,
            exclude={
                "publisher_id", "publisher", 
                "label", "authors", "books",
            },
        )

        for author_data in data.authors:
            author = self._create_or_get_author(author_data.id, author_data.name)
            self.work_author_repo.create(
                WorkAuthorCreateSchema(
                    work_id=work.id,
                    author_id=author.id,
                    role=author_data.role
                )
            )
        for book_data in data.books:
            self.book_service.create(book_data, work.id)

        
        return work
    
    def update(self, key: int, data: UpdateSchema):
        publisher = self._create_or_get_publisher(data.publisher_id, data.publisher)
        label = self._create_or_get_label(publisher, data.label_id, data.label)
        data.label_id = label.id

        work = self.repo.update(
            key,
            data,
            exclude={
                "publisher_id", "publisher", 
                "label", "authors", "books",
            },
        )

        for work_author in work.work_authors:
            self.work_author_repo.delete(work_author)

        for author_data in data.authors:
            author = self._create_or_get_author(author_data.id, author_data.name)
            self.work_author_repo.create(
                WorkAuthorCreateSchema(
                    work_id=work.id,
                    author_id=author.id,
                    role=author_data.role
                )
            )

        sync_data_and_records(
            self.book_service,
            {"work_id": key},
            data.books,
            work.books,
        )


        return work


    def get_all(self):
        return self.repo.get_all_with_properties()

    def get(self, key: int):
        return self.repo.get_with_books(key)

    def get_author_works(self, author_id: int):
        return self.repo.get_author_works(author_id)

    def get_publisher_works(self, publisher_id: int):
        return self.repo.get_publisher_works(publisher_id)
    
def get_work_service(session: Session = Depends(get_session)):
    return WorkService(
        WorkRepository(session),
        PublisherRepository(session),
        LabelRepository(session),
        AuthorRepository(session),
        WorkAuthorRepository(session),
        get_book_service(session),
    )
    