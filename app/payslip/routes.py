from fastapi import APIRouter, Depends, status
from .schemas import CreateSchema, ResponseSchema, UpdateSchema
from .repository import get_repository, Repository
from typing import Annotated

router = APIRouter(prefix="/api/payslip")

RepoDep = Annotated[Repository, Depends(get_repository)]

@router.get("", response_model=list[ResponseSchema])
def get_all(repository: RepoDep):
    return repository.get_all()

@router.get("/latest", response_model=CreateSchema)
def get_latest(repository: RepoDep):
    return repository.get_latest()

@router.get("/{key}", response_model=UpdateSchema)
def get(key: int, repository: RepoDep):
    return repository.get(key)

@router.post("", response_model=ResponseSchema)
def create(data: CreateSchema, repository: RepoDep):
    return repository.create(data)

@router.put("/{key}", response_model=ResponseSchema)
def update(key: int, data: UpdateSchema, repository: RepoDep):
    return repository.update(key, data)

@router.delete("/{key}", status_code=status.HTTP_204_NO_CONTENT)
def delete(key: int, repository: RepoDep):
    repository.delete(key)
