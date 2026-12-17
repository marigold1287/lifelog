from pydantic import BaseModel, Field, field_validator, ConfigDict
from app.book.schemas import  AliasCreate, AliasResponse, AliasUpdate
from app.db import  normalize_value
from app.validators import filter_records, deduplicate_records
from typing import get_args

class ValidatorMixin:
    name: str = Field(min_length=1)
    yomigana: str | None = Field(min_length=1, default=None)
    note: str | None = Field(min_length=1, default=None)

    model_config = ConfigDict(
        str_strip_whitespace=True,
        coerce_numbers_to_str=True,
    )

    @field_validator("yomigana", "note")
    @classmethod
    def normalize_yomigana_note(cls, value) -> str | None:
        return normalize_value(value)

    @field_validator("aliases", mode="after")
    @classmethod
    def deduplicate_aliases(
        cls, records
    ):
        return deduplicate_records(records, "alias")


class BaseSchema(BaseModel):
    name: str
    yomigana: str | None
    note: str | None

class ResponseSchema(BaseSchema):
    id: int
    aliases: list[AliasResponse]

class CreateSchema(ValidatorMixin, BaseSchema):
    aliases: list[AliasCreate] = Field(default_factory=list)

    @field_validator("aliases", mode="before")
    @classmethod
    def filter_aliases(cls, records):
        item_type = get_args(cls.model_fields["aliases"].annotation)[0]
        return filter_records(records, item_type)

class UpdateSchema(CreateSchema):
    aliases: list[AliasUpdate] = Field(default_factory=list)
