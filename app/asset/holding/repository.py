from datetime import date
from fastapi import Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.db import get_session
from app.asset.models import Holding, Entry, Account, AccountType, Transaction
from .schemas import InputSchema, AccountSummarySchema, HoldingSummarySchema
from app.commons import BaseRepository
from decimal import Decimal

class HoldingRepository(BaseRepository[Holding, InputSchema, InputSchema]):
    model = Holding
    default_order_by = (Holding.type, )

    _excluded_types = {
        AccountType.EXPENSE,
        AccountType.INCOME,
        AccountType.PAYMENT,
        AccountType.DEDUCTION,
        AccountType.EQUITY,
        AccountType.TAX_FREE_PAYMENT,
    }

    _acquisition_cost = func.sum(Entry.quantity * Entry.unit_price / Holding.price_per_units).label("acquisition_cost")

    _total_quantity = func.sum(Entry.quantity).label("total_quantity")

    def get_acquisition_costs(self) -> dict:
        rows = self.session.execute(
            select(
                Entry.holding_id,
                Entry.quantity,
                Entry.unit_price,
                Holding.price_per_units,
            )
            .join(Holding, Entry.holding_id == Holding.id)
            .join(Account, Entry.account_id == Account.id)
            .join(Transaction, Entry.transaction_id == Transaction.id)
            .where(
                Account.type.notin_(self._excluded_types),
                Transaction.trade_date <= date.today(),
            )
            .order_by(
                Transaction.trade_date,
                (Entry.quantity < 0),  # 同じ日は買い(False)を先に
                Entry.id,
            )
        ).all()

        positions = {}  # holding_id -> (数量, 原価)
        for holding_id, qty, price, per_units in rows:
            total_qty, cost = positions.get(holding_id, (Decimal(0), Decimal(0)))
            if qty > 0:
                cost += qty * price / per_units
            elif qty < 0 and total_qty > 0:
                cost += cost * qty / total_qty  # qtyは負なので原価が減る
            positions[holding_id] = (total_qty + qty, cost)

        return {holding_id: cost for holding_id, (_, cost) in positions.items()}

    def get_holding_summaries(self):
        records = self.session.execute(
            select(
                Holding.id,
                Holding.name,
                Holding.type,
                Holding.symbol,
                Holding.price_per_units,
                self._total_quantity,
                # self._acquisition_cost,
            )
            .join(Entry, Entry.holding_id == Holding.id)
            .join(Account, Entry.account_id == Account.id)
            .join(Transaction, Entry.transaction_id == Transaction.id)
            .where(
                Account.type.notin_(self._excluded_types),
                Transaction.trade_date <= date.today()
            )
            .group_by(
                Holding.id,
                Holding.name,
                Holding.type,
                Holding.symbol,
                Holding.price_per_units,
            )
        ).mappings().all()

        acquisition_costs = self.get_acquisition_costs()

        return [
            HoldingSummarySchema.model_validate({**record, "acquisition_cost": acquisition_costs.get(record["id"], Decimal(0))})
            for record in records
        ]

    def get_account_summaries(self, key: int) -> list[AccountSummarySchema]:
        records = self.session.execute(
            select(
                Account.name,
                Holding.price_per_units,
                self._total_quantity,
            )
            .join(Holding, Entry.holding_id == Holding.id)
            .join(Account, Entry.account_id == Account.id)
            .join(Transaction, Entry.transaction_id == Transaction.id)
            .where(
                Account.type.notin_(self._excluded_types),
                Holding.id == key,
                Transaction.trade_date <= date.today()
            )
            .group_by(
                Holding.price_per_units,
                Account.name,
            )
        ).mappings().all()

        acquisition_costs = self.get_acquisition_costs()

        return [
            AccountSummarySchema.model_validate({**record, "acquisition_cost": acquisition_costs.get(key, Decimal(0))})
            for record in records
        ]

def get_holding_repository(session: Session = Depends(get_session)) -> HoldingRepository:
    return HoldingRepository(session)
    