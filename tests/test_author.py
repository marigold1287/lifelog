import pytest
from pydantic import ValidationError
from app.book.author.services import get_author_service, AuthorService
from app.book.author.schemas import CreateSchema, UpdateSchema
from app.book.schemas import AliasRecord, AliasCreate, AliasUpdate


@pytest.fixture
def author_service(session) -> AuthorService:
    return get_author_service(session)

@pytest.fixture
def create_schema():
    return CreateSchema(
        name="ケイ",
        yomigana="けい",
        aliases=[
            AliasCreate(alias="kei"),
        ],
    )

def test_create_success(create_schema, author_service):
    assert create_schema.name == "ケイ"
    assert create_schema.yomigana == "けい"
    assert len(create_schema.aliases) == 1
    assert create_schema.aliases[0].alias == "kei"

    author_service.create(create_schema)

    authors = author_service.get_all()

    assert len(authors) == 1

def test_create_and_delete_success(create_schema: CreateSchema, author_service: AuthorService):
    record = author_service.create(create_schema)
    
    for alias in record.aliases:
        author_service.alias_repo.delete(alias)

    author_service.repo.session.commit()

    assert len(record.aliases) == 0

def test_create_and_update_success(session, create_schema: CreateSchema, author_service: AuthorService):
    record = author_service.create(create_schema)

    session.commit()

    data = UpdateSchema(
        name=record.name,
        yomigana=record.yomigana,
        note=record.note,
        aliases=[
            AliasUpdate(id=a.id, alias=a.alias)
            for a in record.aliases
        ]
    )
    print(data)

    data.aliases[0].alias = "hogehoge"

    data.aliases.extend([
        AliasUpdate(id=None, alias= "foo"),
        AliasUpdate(id=None, alias= "bar"),
    ])

    updated = author_service.update(record.id, data)

    session.commit()

    assert len(updated.aliases) == 3

    assert updated.aliases[0].alias == "hogehoge"


def test_create_schema_empty_name_fails(create_schema):
    with pytest.raises(ValidationError):
        CreateSchema(
            name="",
            yomigana="けい",
            aliases=[
                {"id": None, "alias": "kei"},
            ],
        )