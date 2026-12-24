from pydantic import BaseModel, ConfigDict,  field_validator, Field
from app.validators import NonEmptyStr
from app.db import validate_non_empty_string, DomainValidationError, normalize_value
from .models import Work
from app.book.book.schemas import (
    BookCreateSchema, BookUpdateSchema, ItemSchema as BookItemSchema
)

class AuthorSchema(BaseModel):
    id: int
    name: str
    role: str | None



class AuthorCreateSchema(BaseModel):
    id: int | None
    name: str
    role: NonEmptyStr

    model_config = ConfigDict(
        coerce_numbers_to_str=True,
        str_strip_whitespace=True
    )

class AuthorUpdateSchema(AuthorCreateSchema):
    pass

class ItemSchema(BaseModel):
    title: str
    yomigana: str | None
    publisher: str
    publisher_id: int
    label: str
    label_id: int
    authors: list[AuthorSchema]
    books: list[BookItemSchema]

class CreateSchema(BaseModel):
    title: str = Field(min_length=1)
    yomigana: NonEmptyStr
    publisher: str
    publisher_id: int | None
    label: str
    label_id: int | None
    authors: list[AuthorCreateSchema]
    books: list[BookCreateSchema]

    model_config = ConfigDict(
        coerce_numbers_to_str=True,
        str_strip_whitespace=True
    )

class UpdateSchema(CreateSchema):
    authors: list[AuthorUpdateSchema]
    books: list[BookUpdateSchema]

# class InputSchema(BaseModel):
#     title: str = Field(min_length=1)
#     yomigana: NonEmptyStr
#     publisher: str
#     publisher_id: int | None
#     label: str
#     label_id: int | None
#     authors: list[AuthorCreateSchema]
#     books: list[BookInputSchema]

#     model_config = ConfigDict(
#         coerce_numbers_to_str=True,
#         str_strip_whitespace=True
#     )

class Ref(BaseModel):
    id: int
    name: str
    aliases: list[str] = Field(default_factory=list)

class ResponseSchema(BaseModel):
    id: int
    title: str
    yomigana: str | None
    publisher: Ref
    label: str
    authors: list[Ref]

def to_response_schema(work: Work) -> ResponseSchema:
    return ResponseSchema(
        id=work.id,
        title=work.title,
        yomigana=work.yomigana,
        publisher=Ref(
            id=work.label.publisher_id,
            name=work.label.publisher.name,
        ),
        label=work.label.name,
        authors=[
            Ref(id=work_author.author_id, name=work_author.author.name) 
            for work_author in work.work_authors
        ],
    )


def to_input_schema(work: Work) -> ItemSchema:
    authors = [
        AuthorSchema(**author)
        for author in work.authors
    ]
    books = [
        BookItemSchema.model_validate(book)
        for book in work.books
    ]

    return ItemSchema(
        title=work.title,
        yomigana=work.yomigana,
        publisher=work.publisher.name,
        publisher_id=work.label.publisher_id,
        label=work.label.name,
        label_id=work.label_id,
        authors=authors,
        books=books,
    )