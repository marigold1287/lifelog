from pydantic import BaseModel, Field, field_validator, ConfigDict, ValidationError
from app.book.schemas import AliasRecord
from app.db import validate_non_empty_string, normalize_value
from app.validators import filter_records

def deduplicate_records(records, field_name):
    if not isinstance(records, list):
        return records

    seen = set()
    unique_records = []

    for record in records:
        value = getattr(record, field_name)
        if value not in seen:
            seen.add(value)
            unique_records.append(record)

    return unique_records

class ValidatorMixin:
    @field_validator("yomigana", "note")
    @classmethod
    def normalize_yomigana_note(cls, value) -> str | None:
        return normalize_value(value)

    @field_validator("aliases", mode="before")
    @classmethod
    def filter_aliases(cls, records):
        return filter_records(records, AliasRecord)

    @field_validator("aliases", mode="after")
    @classmethod
    def deduplicate_aliases(
        cls, records
    ):
        return deduplicate_records(records, "alias")


class BaseSchema(BaseModel):
    name: str = Field(min_length=1)
    yomigana: str | None = Field(min_length=1, default=None)
    note: str | None = Field(min_length=1, default=None)
    aliases: list[AliasRecord] = Field(default_factory=list)

    model_config = ConfigDict(
        str_strip_whitespace=True,
        coerce_numbers_to_str=True,
    )

class CreateSchema(ValidatorMixin, BaseSchema):
    pass

class ResponseSchema(BaseSchema):
    id: int

class UpdateSchema(CreateSchema):
    pass

