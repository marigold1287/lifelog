from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import selectinload
from typing import Annotated
from app.asset.models import TxType, Transaction, Entry
from .schemas import TransactionResponseSchema, TransactionDetailSchema, CreateSchema, UpdateSchema, EntryResponseSchema
from .repository import get_transaction_repository, TransactionRepository, EntryRepository, get_entry_repository
from .services import get_transaction_service, TransactionService

router = APIRouter(prefix="/api/transaction")

TransactionRepo = Annotated[TransactionRepository, Depends(get_transaction_repository)]
EntryRepo = Annotated[EntryRepository, Depends(get_entry_repository)]
Service = Annotated[TransactionService, Depends(get_transaction_service)]

@router.get("", response_model=list[TransactionResponseSchema])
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
    return repo.get_with_transaction(key)

@router.get("/{key}", response_model=TransactionDetailSchema)
def get(key: int, repo: TransactionRepo):
    return repo.get_with_entries(key)

@router.post("", response_model=TransactionDetailSchema)
def create(data: CreateSchema, service: Service):
    transaction = service.create_transaction(data)

    return transaction



@router.put("/{key}", response_model=TransactionDetailSchema)
def update(key: int, data: UpdateSchema, service: Service):
    return service.update_transaction(key, data)
        


@router.delete("/{key}", status_code=status.HTTP_204_NO_CONTENT)
def delete(key: int, repo: TransactionRepo):
    repo.delete(key)




