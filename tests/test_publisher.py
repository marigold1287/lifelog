import pytest
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.book.schemas import AliasUpdate
from app.book.publisher.models import Publisher, PublisherAlias
from app.book.publisher import schemas
from app.book.publisher.services import get_publisher_service

# =========================
# Schema
# =========================

@pytest.fixture()
def service(session):
    return get_publisher_service(session)

@pytest.fixture
def publisher_create():
    return schemas.CreateSchema(
        name="講談社",
        yomigana="こうだんしゃ",
        aliases=[
            {"id": None, "alias": "Kodansha"},
        ],
    )


def test_create_schema_success():
    schema = schemas.CreateSchema(
        name="講談社",
        yomigana="こうだんしゃ",
        aliases=[
            {"id": None, "alias": "Kodansha"},
        ],
    )

    assert schema.name == "講談社"
    assert schema.yomigana == "こうだんしゃ"
    assert len(schema.aliases) == 1
    assert schema.aliases[0].alias == "Kodansha"


def test_create_schema_empty_name_fails():
    with pytest.raises(ValidationError):
        schemas.CreateSchema(
            name="",
            yomigana="こうだんしゃ",
            aliases=[
                {"id": None, "alias": "Kodansha"},
            ],
        )


def test_create_schema_space_only_name_fails():
    with pytest.raises(ValidationError):
        schemas.CreateSchema(
            name="    ",
            yomigana="こうだんしゃ",
            aliases=[
                {"id": None, "alias": "Kodansha"},
            ],
        )


def test_create_schema_normalizes_yomigana():
    schema = schemas.CreateSchema(
        name="講談社",
        yomigana="  こうだんしゃ  ",
        aliases=[],
    )

    assert schema.yomigana == "こうだんしゃ"


def test_create_schema_empty_yomigana_becomes_none():
    schema = schemas.CreateSchema(
        name="講談社",
        yomigana="    ",
        aliases=[],
    )

    assert schema.yomigana is None


@pytest.mark.parametrize(
    "alias",
    ["", "   ", None],
)
def test_create_schema_removes_empty_alias_record(alias):
    schema = schemas.CreateSchema(
        name="講談社",
        yomigana="こうだんしゃ",
        aliases=[
            {"id": None, "alias": alias},
        ],
    )

    assert schema.aliases == []


def test_create_schema_strips_alias():
    schema = schemas.CreateSchema(
        name="講談社",
        yomigana="こうだんしゃ",
        aliases=[
            {"id": None, "alias": "  Kodansha  "},
        ],
    )

    assert schema.aliases[0].alias == "Kodansha"


def test_create_schema_converts_alias_to_string():
    schema = schemas.CreateSchema(
        name="講談社",
        yomigana="こうだんしゃ",
        aliases=[
            {"id": None, "alias": 123},
        ],
    )

    assert schema.aliases[0].alias == "123"


def test_create_schema_removes_empty_aliases_and_keeps_valid_records():
    schema = schemas.CreateSchema(
        name="講談社",
        yomigana="こうだんしゃ",
        aliases=[
            {"id": None, "alias": "Kodansha"},
            {"id": None, "alias": ""},
            {"id": None, "alias": "  "},
            {"id": None, "alias": "Kodansha-Kai"},
        ],
    )

    assert [record.alias for record in schema.aliases] == [
        "Kodansha",
        "Kodansha-Kai",
    ]


# =========================
# Model
# =========================

@pytest.fixture
def publisher(session):
    publisher = Publisher(
        name="講談社",
        yomigana="こうだんしゃ",
    )
    session.add(publisher)

    alias = PublisherAlias(
        alias="Kodansha",
        publisher=publisher,
    )
    session.add(alias)

    session.flush()

    return publisher


def test_publisher_insert_success(session):
    publisher = Publisher(name="hoge")

    session.add(publisher)
    session.commit()

    assert publisher.id is not None


def test_publisher_insert_empty_name_fails(session):
    with pytest.raises(IntegrityError):
        session.add(Publisher(name=""))

        session.commit()


def test_publisher_insert_space_only_name_fails(session):
    with pytest.raises(IntegrityError):
        session.add(Publisher(name="    "))
        session.commit()


@pytest.mark.parametrize(
    "yomigana",
    ["", "   "],
)
def test_publisher_empty_string_yomigana_raise_error(session, yomigana):
    with pytest.raises(IntegrityError):
        session.add(
            Publisher(
                name="ほげ",
                yomigana=yomigana,
            )
        )
        session.commit()


# =========================
# Repository
# =========================

def test_create_repository(publisher_create, service):
    publisher = service.create(publisher_create)

    assert publisher.id is not None
    assert publisher.name == "講談社"
    assert publisher.yomigana == "こうだんしゃ"
    assert len(publisher.aliases) == 1
    assert publisher.aliases[0].alias == "Kodansha"


def test_update_repository(publisher, service):
    current = schemas.UpdateSchema(
        name=publisher.name,
        yomigana=publisher.yomigana,
        aliases=[
            AliasUpdate(
                alias=alias.alias,
                id=alias.id
            )
            for alias in publisher.aliases
        ]
    )

    current.yomigana = "こうだんしゃかい"
    current.aliases[0].alias = "Kodansha-Kai"

    updated = service.update(
        publisher.id,
        current,
    )

    assert updated.yomigana == "こうだんしゃかい"
    assert len(updated.aliases) == 1
    assert updated.aliases[0].alias == "Kodansha-Kai"


# =========================
# Database
# =========================

def test_no_publisher(session):
    publishers = session.execute(
        select(Publisher)
    ).scalars().all()

    assert len(publishers) == 0

