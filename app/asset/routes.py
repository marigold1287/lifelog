from fastapi import APIRouter, Depends, Query
from typing import Annotated
from sqlalchemy.orm import Session
from app.db import get_session
from app.func import date_text_to_date, parse_query_text
from .schemas import AssetResponseSchema
from .account import account_router
from .holding import holding_router
from .transaction import transaction_router
from .price import price_router
from .shop import shop_router
from .repository import AssetRepository, KakeiboRepository

router = APIRouter()

asset_router = APIRouter(prefix="/api/asset")

router.include_router(asset_router)
router.include_router(account_router)
router.include_router(holding_router)
router.include_router(transaction_router)
router.include_router(price_router)
router.include_router(shop_router)


@asset_router.get("", response_model=list[AssetResponseSchema])
def get_daily_by_category(session: Session = Depends(get_session)):
    repo = AssetRepository(session)
    return repo.get_history()



@asset_router.get("/kakeibo")
def get_statistics(
    year: Annotated[int, Query(ge=1900, le=2100)],
    month: Annotated[int | None, Query(ge=1, le=12)] = None,
    session: Session = Depends(get_session), 
):
    repo = KakeiboRepository(session)

    return repo.get_statistics(year, month)



@asset_router.get("/kakeibo/entry")
def get_entries(
    year: Annotated[int | None, Query(ge=1900, le=2100)] = None,
    month: Annotated[int | None, Query(ge=1, le=12)] = None,
    session: Session = Depends(get_session), 
):
    repo = KakeiboRepository(session)

    return repo.get_entries(year, month)


@asset_router.get("/kakeibo/search")
def kakeibo_search(
    start_date: str | None = None,
    end_date: str | None = None,
    shop: str | None = None,
    account_id: int | None = None,
    item_or_memo: str | None = None,
    session: Session = Depends(get_session), 
):
    repo = KakeiboRepository(session)

    parsed_shop_query = None
    parsed_item_or_memo_query = None
    if start_date is not None:
        start_date = date_text_to_date(start_date)
    if end_date is not None:
        end_date = date_text_to_date(end_date)
    if shop is not None:
        parsed_shop_query = parse_query_text(shop)
    if item_or_memo is not None:
        parsed_item_or_memo_query = parse_query_text(item_or_memo)

    return repo.search_kakeibo_entries(
        start_date, 
        end_date,
        account_id,
        parsed_shop_query,
        parsed_item_or_memo_query,
    )