
from sqlalchemy.orm import Session, selectinload, joinedload
from sqlalchemy import select
from app.db import safe_commit, sync_records, NotFoundError
from .schemas import AuthorCreateSchema, CreateSchema, UpdateSchema
from .models import Work, WorkAuthor
from app.book.book.models import Book, BookReading
from app.book.book.schemas import BookInputSchema
from app.book.publisher.models import Label, Publisher
from app.book.author.models import Author
from app.commons import BaseRepository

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


def get_all(session: Session) -> list[Work]:
    return session.execute(
        select(Work).options(
            selectinload(Work.work_authors)
                .joinedload(WorkAuthor.author),
            joinedload(Work.label)
                .joinedload(Label.publisher)
        )
    ).scalars().all()

def get(session: Session, key: int) -> Work:
    work = session.execute(
        select(Work)
        .options(selectinload(Work.work_authors).joinedload(WorkAuthor.author))
        .options(joinedload(Work.label).joinedload(Label.publisher))
        .options(selectinload(Work.books).selectinload(Book.read_dates))
        .where(Work.id == key)
    ).scalars().first()

    if work is None:
        raise NotFoundError("データが見つかりませんでした。IDを確認してください")

    return work

def create(session: Session, data: CreateSchema) -> Work:
    label = get_or_create_publisher_and_label(
        session, 
        data.publisher, 
        data.publisher_id,
        data.label, 
        data.label_id
    )
    work = Work(
        title=data.title,
        yomigana=data.yomigana,
        label=label
    )
    session.add(work)

    for work_author in data.authors:
        author = get_or_create_author(session, work_author)

        record  = WorkAuthor(
            work=work,
            author=author,
            role=work_author.role
        )
        session.add(record)

    for record in data.books:
        new_book = Book(
            title=record.title,
            volume=record.volume,
            isbn=record.isbn,
            ndlbib=record.ndlbib,
            amazon_asin=record.amazon_asin,
            registration_date=record.registration_date,
        )
        work.books.append(new_book)
        for read_date in record.read_dates:
            new_book.read_dates.append(
                BookReading(read_date=read_date.read_date)
            )

    safe_commit(session)
    session.refresh(work)

    return work

def get_or_create_author(session: Session, record: AuthorCreateSchema):
    if record.id is None:
        return Author(
            name=record.name,
        )

    return session.get(Author, record.id)

def get_or_create_publisher_and_label(
        session: Session, 
        publisher: str, 
        publisher_id: int | None,
        label_name: str, 
        label_id: int | None
    ):
    if publisher_id is None:
        publisher = Publisher(name=publisher)
        session.add(publisher)
        label = Label(
            name=label_name,
            publisher=publisher
        )
        session.add(label)
    else:
        publisher = session.get(Publisher, publisher_id)
        if label_id is None:
            label = Label(
                name=label_name,
                publisher=publisher
            )
            session.add(label)
        else:
            label = session.get(Label, label_id)
    return label

def update(session: Session, key: int, data: UpdateSchema):
    work = session.get(Work, key)

    # タイトル
    work.title = data.title
    work.yomigana = data.yomigana

    # 著者
    for work_author in work.work_authors:
        session.delete(work_author)

    for work_author in data.authors:
        author = get_or_create_author(session, work_author)

        record  = WorkAuthor(
            work=work,
            author=author,
            role=work_author.role
        )
        session.add(record)

    # 出版社
    label = get_or_create_publisher_and_label(session, data.publisher, data.publisher_id, data.label, data.label_id)
    work.label = label

    # 書籍
    def update_book(current: Book, update: BookInputSchema):
        current.title = update.title
        current.volume = update.volume
        current.isbn = update.isbn
        current.ndlbib = update.ndlbib
        current.amazon_asin = update.amazon_asin
        current.registration_date = update.registration_date
        
        sync_records(
            session,
            current.read_dates,
            update.read_dates,
            update=lambda read_date, record: setattr(read_date, "read_date", record.read_date),
            create=lambda record: current.read_dates.append(
                BookReading(read_date=record.read_date)
            ),
        )
    def create_book(record: BookInputSchema):
        new_book = Book(
            title=record.title,
            volume=record.volume,
            ndlbib=record.ndlbib,
            isbn=record.isbn,
            amazon_asin=record.amazon_asin,
            registration_date=record.registration_date,
        )
        work.books.append(new_book)
        for read_date in record.read_dates:
            new_book.read_dates.append(
                BookReading(read_date=read_date.read_date)
            )

    sync_records(
        session,
        work.books,
        data.books,
        update=update_book,
        create=create_book,
    )

    safe_commit(session)

    return work


def delete(session: Session, key: int) -> None:
    work = session.get(Work, key)

    if work is None:
        raise NotFoundError("データが見つかりませんでした。IDを確認してください")

    session.delete(work)

    safe_commit(session)
