from pydantic import BaseModel, field_validator, Field, ConfigDict
from app.db import normalize_value

class AliasRecord(BaseModel):
    id: int | None = Field(default=None, exclude=True)
    alias: str = Field(min_length=1)

    model_config = ConfigDict(
        str_strip_whitespace=True,
        coerce_numbers_to_str=True,
    )

class ValidatorMixin:
    @field_validator("alias")
    @classmethod
    def normalize_alias(cls, value) -> str | None:
        return normalize_value(value)

    model_config = ConfigDict(
        str_strip_whitespace=True,
        coerce_numbers_to_str=True,
    )

class AliasResponse(BaseModel):
    id: int
    alias: str

class AliasCreate(ValidatorMixin, BaseModel):
    alias: str = Field(min_length=1)

class AliasUpdate(AliasCreate):
    id: int | None = Field(default=None, exclude=True)
