from fastapi import Depends
from sqlalchemy.orm import Session
from app.commons import BaseService
from app.db import get_session
from .schemas import CreateSchema, UpdateSchema
from .models import Daily
from .repository import DailyRepository

class DailyService(BaseService[Daily, CreateSchema, UpdateSchema]):
    pass


def get_daily_service(session: Session = Depends(get_session)):
    return DailyService(DailyRepository(session))