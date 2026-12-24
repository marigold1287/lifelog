
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from app.db import NotFoundError
from app.book.schemas import AliasCreate, AliasUpdate
from .schemas import UpdateSchema, CreateSchema, LabelCreate, LabelUpdate
from .models import Publisher, PublisherAlias, Label
from app.commons import BaseRepository

class PublisherRepository(BaseRepository[Publisher, CreateSchema, UpdateSchema]):
    model = Publisher

    def get_all_with_alias_and_labels(self):
        return super()._get_list(selectinload(Publisher.aliases), selectinload(Publisher.labels))

    def get_with_alias_and_labels(self, key: int):
        return self._get_with(key, selectinload(Publisher.aliases), selectinload(Publisher.labels))

class AliasRepository(BaseRepository[PublisherAlias, AliasCreate, AliasUpdate]):
    model = PublisherAlias


class LabelRepository(BaseRepository[Label, LabelCreate, LabelUpdate]):
    model = Label
