from pydantic import BaseModel, model_validator, field_validator, Field, ConfigDict
from app.db import validate_non_empty_string, DomainValidationError

class AliasRecord(BaseModel):
    id: int | None = Field(default=None, exclude=True)
    alias: str = Field(min_length=1)

    model_config = ConfigDict(
        str_strip_whitespace=True,
        coerce_numbers_to_str=True,
    )
