from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db import get_session
from . import repository as repo

router = APIRouter(prefix="/api/price")

@router.post("/fetch")
async def fetch_holding_prices(session: Session = Depends(get_session)):
    return await repo.fetch_prices(session)

@router.get("/holding/{holding_id}")
def fetch_holding_prices(holding_id: int, session: Session = Depends(get_session)):
    return repo.get_prices(session, holding_id)
