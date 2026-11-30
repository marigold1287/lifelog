from fastapi import Depends
from typing import Annotated
from sqlalchemy.orm import Session
from app.db import get_session
from .schemas import EntrySchema, ResponseSchema, HoldingSummarySchema, AccountSummarySchema, InputSchema
from app.asset.models import Price, Holding
from decimal import Decimal
from dataclasses import dataclass
from app.commons import BaseService
from .repository import get_holding_repository, HoldingRepository
from app.asset.price.repository import get_latest_prices, get_latest_price


HoldingRepo = Annotated[HoldingRepository, Depends(get_holding_repository)]

class HoldingService(BaseService[Holding, InputSchema, InputSchema]):
    def get_all(self):
        price_map = get_latest_prices(self.repo.session)

        holdings = self.repo.get_all()

        holding_summaries = self.repo.get_holding_summaries()

        summary_by_id = {summary.id: summary for summary in holding_summaries}

        stats_of_holdings = {
            holding.id: get_stats(summary_by_id[holding.id], price_map.get(holding.id))
            for holding in holdings
            if holding.id in summary_by_id
        }

        responses = [
            to_response_schema(holdings, stats_of_holdings.get(holdings.id))
            for holdings in holdings
        ]

        responses.append(total_assets(stats_of_holdings.values()))
        
        return responses


    def get_accounts_summary(self, key: int):
        summaries = self.repo.get_account_summaries(key)
        holding = self.repo.get(key)
        latest_price = get_latest_price(self.repo.session, key)
        entries = [
            to_entry_schema(account_summary, latest_price)
            for account_summary in summaries
        ]

        total = calculate_total(summaries, holding.price_per_units, latest_price)

        return [*entries, total]



def get_holding_service(
    repo: HoldingRepository = Depends(get_holding_repository),
) -> HoldingService:
    return HoldingService(repo=repo)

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

def to_response_schema(holding: Holding, stats: HoldingStats | None):
    return ResponseSchema(
        id=holding.id,
        name=holding.name,
        type=holding.type,
        symbol=holding.symbol,
        acquisition_cost=stats.acquisition_cost if stats else 0,
        price_per_units=holding.price_per_units,
        current_value=stats.current_value if stats else None,
        profit_loss=stats.profit_loss if stats else None,
        profit_loss_rate=stats.profit_loss_rate if stats else None,
    )

def total_assets(stats_of_holdings: list[HoldingStats]):
    acquisition_cost = sum(
        [stats.acquisition_cost for stats in stats_of_holdings]
    )

    current_value = sum(
        [stats.current_value for stats in stats_of_holdings]
    )
    profit_loss = round(current_value - acquisition_cost)
    profit_loss_rate = calculate_profit_loss_rate(profit_loss, acquisition_cost, 2)

    return ResponseSchema(
        id=None,
        name="Total",
        type=None,
        symbol=None,
        acquisition_cost=acquisition_cost,
        current_value=current_value,
        price_per_units=1,
        profit_loss=profit_loss,
        profit_loss_rate=profit_loss_rate
    )



def to_entry_schema(
    account_summary: AccountSummarySchema,
    price: Price | None,
) -> EntrySchema:

    stats = HoldingStats(
        price_per_units=account_summary.price_per_units,
        total_quantity=account_summary.total_quantity,
        acquisition_cost=account_summary.acquisition_cost,
        price=price,
    )

    return EntrySchema(
        account=account_summary.name,
        total_quantity=stats.total_quantity,
        average_unit_price=stats.average_unit_price,
        acquisition_cost=stats.acquisition_cost,
        current_value=stats.current_value,
        profit_loss=stats.profit_loss,
        profit_loss_rate=stats.profit_loss_rate,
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
        calculate_current_value(total_quantity, price.price, price_per_units)
        if price is not None
        else None
    )

    profit_loss = (
        round(current_value - acquisition_cost)
        if current_value is not None
        else None
    )


    average_unit_price = calculate_average_unit_price(acquisition_cost, total_quantity, price_per_units)

    return EntrySchema(
        account="Total",
        total_quantity=total_quantity,
        average_unit_price=average_unit_price,
        acquisition_cost=acquisition_cost,
        current_value=current_value,
        profit_loss=profit_loss,
        profit_loss_rate=calculate_profit_loss_rate(profit_loss, acquisition_cost, 2),
    )
