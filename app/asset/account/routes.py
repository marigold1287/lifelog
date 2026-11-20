from typing import Annotated
from fastapi import APIRouter, Depends, status
from .schemas import ResponseSchema, InputSchema
from app.asset.models import AccountType
from .repository import get_account_repository, AccountRepository


router = APIRouter(prefix="/api/account")

AccountRepo = Annotated[AccountRepository, Depends(get_account_repository)]

@router.get("/parent", response_model=list[ResponseSchema])
def get_parents(repo: AccountRepo, exclude_key: int | None=None):
    return repo.get_parents(exclude_key)

@router.get("/leaf", response_model=list[ResponseSchema])
def get_leafs(repo: AccountRepo):
    return repo.get_leafs()

@router.get("/types", response_model=list[str])
def get_types():
    return [a.value for a in AccountType]

@router.get("", response_model=list[ResponseSchema])
def get_all(repo: AccountRepo):
    return repo.get_all()

@router.get("/{key}", response_model=ResponseSchema)
def get(key: int, repo: AccountRepo):
    return repo.get( key)

@router.post("", response_model=ResponseSchema)
def create(data: InputSchema, repo: AccountRepo):
    return repo.create(data)

@router.put("/{key}", response_model=ResponseSchema)
def update(key: int, data: InputSchema, repo: AccountRepo):
    return repo.update(key, data)

@router.delete("/{key}", status_code=status.HTTP_204_NO_CONTENT)
def delete(key: int, repo: AccountRepo):
    return repo.delete(key)




