from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db import get_session
from app.asset.price.repository import get_latest_prices, get_latest_price
from .schemas import ResponseSchema, InputSchema, ResponseDetailSchema, HoldingSummarySchema, EntrySchema
from .services import to_response_schema, to_entry_schema, calculate_total, get_stats, total_assets
from .repository import HoldingRepository, get_holding_repository


router = APIRouter(prefix="/api/holding")

HoldingRepo = Annotated[HoldingRepository, Depends(get_holding_repository)]

@router.get("", response_model=list[ResponseSchema])
def get_list(repo: HoldingRepo, session: Session = Depends(get_session)):
    price_map = get_latest_prices(session)

    holdings = repo.get_all()

    holding_summaries = repo.get_holding_summaries()

    summary_by_id = {summary.id: summary for summary in holding_summaries}

    stats_of_holdings = {
        holding.id: get_stats(summary_by_id[holding.id], price_map.get(holding.id))
        for holding in holdings
        if holding.id in summary_by_id
    }

    responses = [
        to_response_schema(holdings, stats_of_holdings.get(holdings.id))
        for holdings in holdings
    ]

    responses.append(total_assets(stats_of_holdings.values()))
    
    return responses

@router.get("/{key}", response_model=ResponseDetailSchema)
def get(key: int, repo: HoldingRepo):
    return repo.get(key)

@router.get("/{key}/summary", response_model=list[EntrySchema])
def get(key: int, repo: HoldingRepo, session: Session = Depends(get_session)):
    summaries = repo.get_account_summaries(key)
    holding = repo.get(key)
    latest_price = get_latest_price(session, key)
    entries = [
        to_entry_schema(account_summary, latest_price)
        for account_summary in summaries
    ]

    total = calculate_total(summaries, holding.price_per_units, latest_price)

    return [*entries, total]

@router.post("", response_model=ResponseDetailSchema)
def create(data: InputSchema, repo: HoldingRepo):
    return repo.create(data)

@router.put("/{key}", response_model=ResponseDetailSchema)
def update(key: int, data: InputSchema, repo: HoldingRepo):
    return repo.update(key, data)

@router.delete("/{key}", status_code=status.HTTP_204_NO_CONTENT)
def delete(key: int, repo: HoldingRepo):
    return repo.delete(key)




