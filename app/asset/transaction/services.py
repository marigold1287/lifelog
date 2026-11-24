from fastapi import Depends
from sqlalchemy.orm import Session
from app.asset.models import TxType, HoldingType, Transaction, Entry, Holding
from app.db import get_session
from .repository import EntryRepository
from app.asset.price.repository import create_or_get_price_from_entry
from .schemas import EntryInputSchema

def needs_price(tx_type: TxType, holding_type: HoldingType) -> bool:
    return (
        tx_type in (TxType.BUY, TxType.SELL)
        and holding_type in (HoldingType.FUND, HoldingType.STOCK)
    )

class TransactionService:
    def __init__(
        self,
        session: Session,
        entry_repo: EntryRepository,
        # holding_repo: HoldingRepository,
    ):
        self.session = session
        self.entry_repo = entry_repo
        # self.holding_repo = holding_repo

    def add_entry(self, transaction: Transaction, data: EntryInputSchema) -> Entry:
        entry = self.entry_repo.create_for_transaction(transaction, data)
        holding = self.session.get(Holding, entry.holding_id)
        if needs_price(transaction.type, holding.type):
            create_or_get_price_from_entry(self.session, entry)
        return entry

def get_transaction_service(session: Session = Depends(get_session)) -> TransactionService:
    return TransactionService(
        session=session,
        entry_repo=EntryRepository(Entry, session),
        # holding_repo=HoldingRepository(Holding, session),
    )
