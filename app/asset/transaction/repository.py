from sqlalchemy.orm import Session
from collections import defaultdict
from typing import Annotated
from sqlalchemy import select, func, extract
from sqlalchemy.orm import joinedload, selectinload
from fastapi import Depends
from app.db import get_session
from app.asset.models import Transaction, Entry, TxType, Account, HoldingType, Holding, AccountTaxKeyType, AccountType
from .schemas import CreateSchema, UpdateSchema, EntryUpdateSchema, EntryCreateSchema
from app.commons import BaseRepository
from dataclasses import dataclass

@dataclass
class DeductibleExpense:
    ideco: float = 0
    unlisted_dividend: float = 0
    withholding_tax: float = 0
    misc_income: float = 0
    furusato_nozei: float = 0
    life_insurance_new: float = 0
    care_medical_insurance: float = 0
    social_insurance: float = 0
    income_tax: float = 0
    resident_tax: float = 0
    total_payment: float = 0
    tax_free_payment: float = 0

class TransactionRepository(BaseRepository[Transaction, CreateSchema, UpdateSchema]):
    model = Transaction
    default_order_by = (Transaction.trade_date.desc(), )

    def get_first_trade_date(self):
        return self.session.execute(select(Transaction.trade_date).order_by(Transaction.trade_date)).scalar()

    def get_with_entries(self, key: int):
        return self._get_with(key, selectinload(Transaction.entries))
    
def get_transaction_repository(session: Session = Depends(get_session)) -> TransactionRepository:
    return TransactionRepository(session)

class EntryRepository(BaseRepository[Entry, EntryCreateSchema, EntryUpdateSchema]):
    model = Entry

    def is_trading_transaction_entry(self, entry: Entry):
        holding = self.session.get(Holding, entry.holding_id)
        if holding is None:
            return False
        return (entry.transaction.type in [TxType.BUY, TxType.SELL]) and (holding.type in [HoldingType.FUND, HoldingType.STOCK])

    def get_with_transaction(self, key: int):
        return self._get_with(key, joinedload(Entry.transaction))

    _deducible_conditions = {
        AccountTaxKeyType.IDECO: (Account.tax_key == AccountTaxKeyType.IDECO, Entry.quantity > 0, Holding.type == HoldingType.CASH),
        AccountTaxKeyType.UNLISTED_DIVIDEND: (Account.tax_key == AccountTaxKeyType.UNLISTED_DIVIDEND,),
        AccountTaxKeyType.WITHHOLDING_TAX: (Account.tax_key == AccountTaxKeyType.WITHHOLDING_TAX,),
        AccountTaxKeyType.MISC_INCOME: (Account.tax_key == AccountTaxKeyType.MISC_INCOME,),
        AccountTaxKeyType.FURUSATO_NOZEI: (Account.tax_key == AccountTaxKeyType.FURUSATO_NOZEI,),
        AccountTaxKeyType.LIFE_INSURANCE_NEW: (Account.tax_key == AccountTaxKeyType.LIFE_INSURANCE_NEW,),
        AccountTaxKeyType.CARE_MEDICAL_INSURANCE: (Account.tax_key == AccountTaxKeyType.CARE_MEDICAL_INSURANCE,),
        AccountTaxKeyType.SOCIAL_INSURANCE: (Account.tax_key == AccountTaxKeyType.SOCIAL_INSURANCE,),
        AccountTaxKeyType.INCOME_TAX: (Account.tax_key == AccountTaxKeyType.INCOME_TAX,),
        AccountTaxKeyType.RESIDENT_TAX: (Account.tax_key == AccountTaxKeyType.RESIDENT_TAX,),
        "total_payment": (Account.type == AccountType.PAYMENT, ),
        "tax_free_payment": (Account.type == AccountType.TAX_FREE_PAYMENT, ),
    }

    def get_total_for_tax_calculate(self) -> dict[Annotated[int, "year"], DeductibleExpense]:
        year = extract("year", Transaction.trade_date)

        stats: dict[Annotated[int, "year"]: dict[Annotated[str, "AccountTaxKeyType"], int]] =  defaultdict(dict)
        for key, where_conds in self._deducible_conditions.items():
            stmt = (
                select(
                    year.label("year"),
                    func.abs(func.sum(Entry.quantity)).label("total"),
                )
                .join(Transaction, Entry.transaction_id == Transaction.id)
                .join(Account, Entry.account_id == Account.id)
                .join(Holding, Entry.holding_id == Holding.id)
                .where(*where_conds)
                .group_by(year)
                .order_by(year)
            )
            rows = self.session.execute(stmt).mappings().all()

            for row in rows:
                stats[row["year"]][key] = row["total"]

        expenses = {
            year: DeductibleExpense(
                ideco=float(str(d.get(AccountTaxKeyType.IDECO, 0))),
                unlisted_dividend=float(str(d.get(AccountTaxKeyType.UNLISTED_DIVIDEND, 0))),
                withholding_tax=float(str(d.get(AccountTaxKeyType.WITHHOLDING_TAX, 0))),
                misc_income=float(str(d.get(AccountTaxKeyType.MISC_INCOME, 0))),
                furusato_nozei=float(str(d.get(AccountTaxKeyType.FURUSATO_NOZEI, 0))),
                life_insurance_new=float(str(d.get(AccountTaxKeyType.LIFE_INSURANCE_NEW, 0))),
                care_medical_insurance=float(str(d.get(AccountTaxKeyType.CARE_MEDICAL_INSURANCE, 0))),
                social_insurance=float(str(d.get(AccountTaxKeyType.SOCIAL_INSURANCE, 0))),
                income_tax=float(str(d.get(AccountTaxKeyType.INCOME_TAX, 0))),
                resident_tax=float(str(d.get(AccountTaxKeyType.RESIDENT_TAX, 0))),
                total_payment=float(str(d.get("total_payment", 0))),
                tax_free_payment=float(str(d.get("tax_free_payment", 0))),
            )
            for year, d in stats.items()
        }

        return expenses

def get_entry_repository(session: Session = Depends(get_session)) -> EntryRepository:
    return EntryRepository(session)


def get_total_by_date(
    session: Session,
    tx_type: TxType,
    account_name: str,
):
    stmt = (
        select(
            Transaction.trade_date,
            func.sum(func.abs(Entry.quantity)).label("total"),
        )
        .join(Transaction, Entry.transaction_id == Transaction.id)
        .join(Account, Entry.account_id == Account.id)
        .where(
            Transaction.type == tx_type,
            Account.name == account_name,
        )
        .group_by(Transaction.trade_date)
        .order_by(Transaction.trade_date)
    )

    return session.execute(stmt).all()
