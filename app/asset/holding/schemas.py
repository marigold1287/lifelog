from pydantic import BaseModel, ConfigDict
import datetime as dt
from app.asset.models import HoldingType
from decimal import Decimal

class ResponseSchema(BaseModel):
    id: int | None
    name: str
    type: HoldingType | None
    symbol: str | None
    acquisition_cost: float
    price_per_units: int
    current_value: float | None
    profit_loss: float | None
    profit_loss_rate: float | None


class HoldingSummarySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    name: str
    type: HoldingType
    symbol: str | None
    price_per_units: int
    total_quantity: Decimal
    acquisition_cost: float

class AccountSummarySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    price_per_units: int
    total_quantity: int
    acquisition_cost: float


class InputSchema(BaseModel):
    name: str
    type: HoldingType
    symbol: str | None
    currency: str
    price_source: str | None
    price_per_units: int

class ResponseDetailSchema(BaseModel):
    id: int
    name: str
    type: HoldingType
    symbol: str | None
    currency: str
    price_source: str | None
    price_per_units: int


class EntrySchema(BaseModel):
    account: str
    total_quantity: float
    average_unit_price: float | None
    acquisition_cost: float
    current_value: float | None
    profit_loss: float | None
    profit_loss_rate: float | None

class PriceSchema(BaseModel):
    date: dt.date
    price: float

