from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db import get_session
from .schemas import to_list_response_schema, ListResponseSchema
from . import repository as repo

router = APIRouter(prefix="/api/shop")

@router.get("", response_model=list[ListResponseSchema])
def get_list(session: Session = Depends(get_session)):
    shops = repo.get_list(session)
    mapping = {s.id: s for s in shops}

    return [to_list_response_schema(shop, mapping)
            for shop in shops]

@router.get("/name", response_model=list[str | None])
def get_shop_name_list(session: Session = Depends(get_session)):
    return repo.get_shop_name_list(session)


