from .schemas import UpdateSchema, CreateSchema
from .models import Daily
from app.commons import BaseRepository

class DailyRepository(BaseRepository[Daily, CreateSchema, UpdateSchema]):
    default_order_by = (Daily.date.desc(), )
    model = Daily
