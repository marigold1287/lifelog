from pydantic import BaseModel, field_validator, Field, ConfigDict
from datetime import date
from app.db import normalize_value
from app.validators import NonEmptyStr
from .models import Book
from .isbn import Isbn

class Ref(BaseModel):
    id: int
    name: str
    aliases: list[str] = Field(default_factory=list)

class ListSchema(BaseModel):
    work_id: int
    title: str
    yomigana: str | None
    publisher: Ref
    label: str
    authors: list[Ref]
    subtitle: str | None
    volume: str | None
    registration_date: date
    read_date: date | None

class ItemSchema(BaseModel):
    id: int
    title: str | None
    volume: str | None
    isbn: str | None
    ndlbib: str | None
    amazon_asin: str | None
    registration_date: date
    read_dates: list["ReadDateSchema"]

    model_config = ConfigDict(
        from_attributes=True
    )

class ReadDateSchema(BaseModel):
    id: int
    read_date: date

class ReadDateCreateSchema(BaseModel):
    id: None
    read_date: date


class ReadDateUpdateSchema(BaseModel):
    id: int | None
    read_date: date

class BookCreateSchema(BaseModel):
    title: NonEmptyStr
    volume: NonEmptyStr
    isbn: NonEmptyStr
    ndlbib: NonEmptyStr
    amazon_asin: NonEmptyStr
    registration_date: date
    read_dates: list[ReadDateCreateSchema]

    @field_validator("isbn", mode="after")
    @classmethod
    def normalize_isbn(cls, value: str | None) -> str | None:
        if value is None:
            return value

        return Isbn(value).isbn13

class BookUpdateSchema(BookCreateSchema):
    id: int | None
    read_dates: list[ReadDateUpdateSchema]

class BookInputSchema(BaseModel):
    id: int | None
    title: str | None
    volume: str | None
    isbn: str | None
    ndlbib: str | None
    amazon_asin: str | None
    registration_date: date
    read_dates: list[ReadDateCreateSchema]

    @field_validator("isbn")
    @classmethod
    def validate_isbn(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None

        return value.strip().replace("-", "").replace("ー", "")


    @field_validator("ndlbib")
    @classmethod
    def validate_ndlbib(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None

        return value.strip()

    
    @field_validator("amazon_asin")
    @classmethod
    def validate_amazon_asin(cls, value: str | None) -> str | None:
        return normalize_value(value)


def to_input_schema(book: Book) -> BookInputSchema:
    read_dates = [
        ReadDateSchema(
            id=reading.id,
            read_date=reading.read_date,
        )
        for reading in book.read_dates
    ]

    return BookInputSchema(
        id=book.id,
        title=book.title,
        volume=book.volume,
        isbn=book.isbn,
        ndlbib=book.ndlbib,
        amazon_asin=book.amazon_asin,
        registration_date=book.registration_date,
        read_dates=read_dates
    )



def to_response_schema(book: Book) -> list[ListSchema]:
    base = {
        "work_id": book.work.id,
        "title": book.work.title,
        "yomigana": book.work.yomigana,
        "publisher": Ref(
            id=book.work.label.publisher_id, 
            name=book.work.label.publisher.name
        ),
        "label": book.work.label.name,
        "authors": [
            Ref(
                id=work_author.author_id,
                name=work_author.author.name,
            )
            for work_author in book.work.work_authors
        ],
        "subtitle": book.title,
        "volume": book.volume,
        "registration_date": book.registration_date,
    }

    if not book.read_dates:
        return [
            ListSchema(
                **base,
                read_date=None,
            )
        ]

    return [
        ListSchema(
            **base,
            read_date=reading.read_date,
        )
        for reading in book.read_dates
    ]