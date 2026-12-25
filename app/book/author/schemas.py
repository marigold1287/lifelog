from pydantic import BaseModel, Field, field_validator, ConfigDict, OnErrorOmit
from app.book.schemas import  AliasCreate, AliasResponse, AliasUpdate
from app.validators import deduplicate_records, NonEmptyStr

class ValidatorMixin:
    name: str = Field(min_length=1)
    yomigana: NonEmptyStr = None
    note: NonEmptyStr = None

    model_config = ConfigDict(
        str_strip_whitespace=True,
        coerce_numbers_to_str=True,
    )

    @field_validator("aliases", mode="after")
    @classmethod
    def deduplicate_aliases(
        cls, records
    ):
        return deduplicate_records(records, "alias")


class BaseSchema(BaseModel):
    name: str
    yomigana: str | None = None
    note: str | None = None

class ResponseSchema(BaseSchema):
    id: int
    aliases: list[AliasResponse]

class _SchemaBase[AliasT: BaseModel](ValidatorMixin, BaseSchema):
    aliases: list[OnErrorOmit[AliasT]] = Field(default_factory=list)

class CreateSchema(_SchemaBase[AliasCreate]):
    pass

class UpdateSchema(_SchemaBase[AliasUpdate]):
    pass
