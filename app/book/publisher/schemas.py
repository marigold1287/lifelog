from pydantic import BaseModel, ConfigDict, Field, field_validator, OnErrorOmit
from app.book.schemas import  AliasCreate, AliasResponse, AliasUpdate
from app.validators import deduplicate_records, NonEmptyStr

class ValidatorMixin:
    name: str = Field(min_length=1)
    yomigana: NonEmptyStr = None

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
    yomigana: str | None

class ResponseSchema(BaseSchema):
    id: int
    aliases: list[AliasResponse] = Field(default_factory=list)
    labels: list["LabelResponse"] = Field(default_factory=list)

class _SchemaBase[AliasT: BaseModel, LabelT: BaseModel](ValidatorMixin, BaseSchema):
    aliases: list[OnErrorOmit[AliasT]] = Field(default_factory=list)
    labels: list[OnErrorOmit[LabelT]] = Field(default_factory=list)

class CreateSchema(_SchemaBase[AliasCreate, "LabelCreate"]):
    pass

class UpdateSchema(_SchemaBase[AliasUpdate, "LabelUpdate"]):
    pass


class LabelResponse(BaseModel):
    id: int
    name: str

class LabelCreate(BaseModel):
    name: str = Field(min_length=1)

    model_config = ConfigDict(
        str_strip_whitespace=True,
        coerce_numbers_to_str=True,
    )

class LabelUpdate(LabelCreate):
    id: int | None = Field(default=None, exclude=True)

