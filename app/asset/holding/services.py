from .schemas import EntrySchema, ResponseSchema, HoldingSummarySchema, AccountSummarySchema
from app.asset.models import Price, HoldingType
from decimal import Decimal
from dataclasses import dataclass

def calculate_average_unit_price(acquisition_cost, quantity, price_per_units):
    if quantity == 0:
        return None

    return (
        acquisition_cost
        / quantity
        * price_per_units
    )

def calculate_current_value(quantity, price, price_per_units, ndigits: int | None=None):
    return round(quantity * price / price_per_units, ndigits)

def calculate_profit_loss_rate(profit_loss, acquisition_cost, ndigits: int | None=None):
    if acquisition_cost == 0:
        return None
    profit_loss_rate = profit_loss / acquisition_cost * 100
    return profit_loss_rate if ndigits is None else round(profit_loss_rate, ndigits)

@dataclass
class HoldingStats:
    price_per_units: int
    total_quantity: Decimal = Decimal("0")
    acquisition_cost: Decimal = Decimal("0")
    price: Price | None = None

    @property
    def current_value(self) -> Decimal | None:
        if self.price is None:
            return None

        return calculate_current_value(
            self.total_quantity, 
            self.price.price, 
            self.price_per_units
        )

    @property
    def average_unit_price(self) -> Decimal | None:
        return calculate_average_unit_price(
            self.acquisition_cost,
            self.total_quantity,
            self.price_per_units,
        )

    @property
    def profit_loss(self) -> Decimal | None:
        current_value = self.current_value

        if current_value is None:
            return None

        return round(current_value - self.acquisition_cost)

    @property
    def profit_loss_rate(self) -> Decimal | None:
        profit_loss = self.profit_loss

        if profit_loss is None:
            return None

        return calculate_profit_loss_rate(profit_loss, self.acquisition_cost, 2)

def get_stats(summary: HoldingSummarySchema, latest_price: Price | None):
    return HoldingStats(
        price_per_units=summary.price_per_units,
        total_quantity=summary.total_quantity,
        acquisition_cost=summary.acquisition_cost,
        price=latest_price
    )

def to_response_schema(stats: HoldingStats, summary: HoldingSummarySchema):
    return ResponseSchema(
        id=summary.id,
        name=summary.name,
        type=summary.type,
        symbol=summary.symbol,
        acquisition_cost=stats.acquisition_cost,
        current_value=stats.current_value,
        profit_loss=stats.profit_loss,
        profit_loss_rate=stats.profit_loss_rate,
    )

def total_assets(stats_of_holdings: list[HoldingStats]):
    acquisition_cost = sum(
        [stats.acquisition_cost for stats in stats_of_holdings]
    )

    current_value = sum(
        [stats.current_value for stats in stats_of_holdings]
    )
    profit_loss = current_value - acquisition_cost
    profit_loss_rate = calculate_profit_loss_rate(profit_loss, acquisition_cost)

    return ResponseSchema(
        id=None,
        name="Total",
        type=None,
        symbol=None,
        acquisition_cost=acquisition_cost,
        current_value=current_value,
        profit_loss=profit_loss,
        profit_loss_rate=profit_loss_rate
    )



def to_entry_schema(
    account_summary: AccountSummarySchema,
    price: Price | None,
) -> EntrySchema:

    current_value = (
        round(account_summary.total_quantity * price.price / account_summary.price_per_units)
        if price is not None
        else None
    )

    profit_loss = (
        round(current_value - account_summary.acquisition_cost)
        if current_value is not None
        else None
    )

    return EntrySchema(
        account=account_summary.name,
        total_quantity=account_summary.total_quantity,
        average_unit_price=(
            account_summary.acquisition_cost / account_summary.total_quantity * account_summary.price_per_units
            if account_summary.total_quantity != 0
            else None
        ),
        acquisition_cost=account_summary.acquisition_cost,
        current_value=current_value,
        profit_loss=profit_loss,
        profit_loss_rate=(
            round(profit_loss / account_summary.acquisition_cost * 100, 2)
            if profit_loss is not None and account_summary.acquisition_cost != 0
            else Decimal("0") if profit_loss is not None
            else None
        ),
    )


def calculate_total(account_summaries: list[AccountSummarySchema], price_per_units: int, price: Price | None) -> EntrySchema:

    total_quantity = sum(
        [
            summary.total_quantity
            for summary in account_summaries
        ]
    )

    acquisition_cost = sum(
        [
            summary.acquisition_cost
            for summary in account_summaries
        ]
    )

    current_value = (
        round(total_quantity * price.price / price_per_units)
        if price is not None
        else None
    )



    profit_loss = (
        round(current_value - acquisition_cost)
        if current_value is not None
        else None
    )


    average_unit_price = (
        acquisition_cost / total_quantity * price_per_units
        if total_quantity != 0
        else None
    )

    return EntrySchema(
        account="Total",
        total_quantity=total_quantity,
        average_unit_price=average_unit_price,
        acquisition_cost=acquisition_cost,
        current_value=current_value,
        profit_loss=profit_loss,
        profit_loss_rate=(
            round(profit_loss / acquisition_cost * 100, 2)
            if profit_loss is not None and acquisition_cost != 0
            else Decimal("0") if profit_loss is not None
            else None
        ),
    )
