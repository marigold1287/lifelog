from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import selectinload
from typing import Annotated
from app.asset.models import TxType, Transaction, Entry
from .schemas import TransactionViewResponseSchema, TransactionResponseSchema, InputSchema, EntryResponseSchema
from .repository import get_transaction_repository, TransactionRepository, EntryRepository, get_entry_repository
from .services import get_transaction_service, TransactionService

router = APIRouter(prefix="/api/transaction")

TransactionRepo = Annotated[TransactionRepository, Depends(get_transaction_repository)]
EntryRepo = Annotated[EntryRepository, Depends(get_entry_repository)]
Service = Annotated[TransactionService, Depends(get_transaction_service)]

@router.get("", response_model=list[TransactionViewResponseSchema])
def get_all(repo: TransactionRepo):
    return repo.get_all()

@router.get("/type-list", response_model=list[str])
def get_type_list():
    return [tx.value for tx in TxType]

@router.get("/first-trade-date")
def get_first_date(repo: TransactionRepo):
    date = repo.get_first_trade_date()
    if date is None:
        return None

    return date.strftime("%Y-%m-%d")

@router.get("/entry/{key}", response_model=EntryResponseSchema)
def get_entry(key: int, repo: EntryRepo):
    return repo.get(key, [selectinload(Entry.transaction)])

@router.get("/{key}", response_model=TransactionResponseSchema)
def get(key: int, repo: TransactionRepo):
    return repo.get(key, [selectinload(Transaction.entries)])


@router.post("", response_model=TransactionResponseSchema)
def create(data: InputSchema, repo: TransactionRepo, service: Service):
    transaction = repo.create(data, {"entries"})
    for entry_data in data.entries:
        service.add_entry(transaction, entry_data)
    repo.session.refresh(transaction, ["entries"])

    return transaction



@router.put("/{key}", response_model=TransactionResponseSchema)
def update(key: int, data: InputSchema, repo: TransactionRepo, entry_repo: EntryRepo, service: Service):
    transaction = repo.update(key, data, exclude={"entries"})
    for entry in list(transaction.entries):
        entry_data = next((d for d in data.entries if d.id == entry.id), None)
        if entry_data is None:
            entry_repo.delete(entry.id)
        else:
            entry_repo.update(entry.id, entry_data, exclude={"id"})
    for entry_data in [d for d in data.entries if d.id is None]:
        service.add_entry(transaction, entry_data)
    repo.session.refresh(transaction, ["entries"])

    return transaction
        


@router.delete("/{key}", status_code=status.HTTP_204_NO_CONTENT)
def delete(key: int, repo: TransactionRepo):
    repo.delete(key)




