from fastapi import Depends
from sqlalchemy.orm import Session
from app.asset.models import TxType, HoldingType, Transaction, Entry, Holding
from app.db import get_session, NotFoundError
from app.asset.holding.repository import get_holding_repository, HoldingRepository
from app.asset.price.repository import create_or_get_price_from_entry
from .schemas import EntryUpdateSchema, CreateSchema, UpdateSchema
from .repository import get_entry_repository, get_transaction_repository, EntryRepository, TransactionRepository

def needs_price(tx_type: TxType, holding_type: HoldingType) -> bool:
    return (
        tx_type in (TxType.BUY, TxType.SELL)
        and holding_type in (HoldingType.FUND, HoldingType.STOCK)
    )

class TransactionService:
    def __init__(
        self,
        session: Session,
        transaction_repo: TransactionRepository,
        entry_repo: EntryRepository,
        holding_repo: HoldingRepository,
    ):
        self.session = session
        self.transaction_repo = transaction_repo
        self.entry_repo = entry_repo
        self.holding_repo = holding_repo

    def create_transaction(self, data: CreateSchema):
        transaction = self.transaction_repo.create(data, exclude={"entries"})
        for entry_data in data.entries:
            entry = self.entry_repo.create(entry_data, exclude=None, transaction_id=transaction.id)
            if needs_price(transaction.type, entry.holding.type):
                create_or_get_price_from_entry(self.session, entry)

        return transaction
    
    def update_transaction(self, key: int, data: UpdateSchema) -> Transaction:
        transaction = self.transaction_repo.update(key, data, exclude={"entries"})

        existing = {e.id: e for e in transaction.entries}
        incoming = {d.id: d for d in data.entries if d.id is not None}

        unknown = incoming.keys() - existing.keys()
        if unknown:
            raise NotFoundError("この取引に属さない明細が含まれています")

        # 削除
        for entry_id in existing.keys() - incoming.keys():
            self.entry_repo.delete(entry_id)

        # 更新
        for entry_id, entry_data in incoming.items():
            entry_data.transaction_id = key
            self.entry_repo.update(entry_id, entry_data, exclude={"id"})

        # 新規
        for entry_data in (d for d in data.entries if d.id is None):
            entry_data.transaction_id = key
            entry = self.entry_repo.create(entry_data)

        # 株価登録 / 更新
        for entry in transaction.entries:
            if needs_price(transaction.type, entry.holding.type):
                create_or_get_price_from_entry(self.session, entry)


        return transaction

def get_transaction_service(session: Session = Depends(get_session)) -> TransactionService:
    return TransactionService(
        session=session,
        transaction_repo=get_transaction_repository(session),
        entry_repo=get_entry_repository(session),
        holding_repo=get_holding_repository(session),
    )
