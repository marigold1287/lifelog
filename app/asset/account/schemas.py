from pydantic import BaseModel, field_validator
from app.asset.models import AccountType

class ResponseSchema(BaseModel):
    id: int
    name: str
    type: AccountType
    currency: str
    parent_id: int | None
    sort_order: int
    label: str
    is_deletable: bool

class InputSchema(BaseModel):
    name: str
    type: AccountType
    currency: str
    sort_order: int
    parent_id: int | None
