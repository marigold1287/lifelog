from sqlalchemy.orm import selectinload
from .schemas import UpdateSchema, CreateSchema, AliasUpdate, AliasCreate
from .models import Author, AuthorAlias
from app.commons import BaseRepository

class AuthorRepository(BaseRepository[Author, CreateSchema, UpdateSchema]):
    model = Author

    def get_all_with_alias(self):
        return super()._get_list(selectinload(Author.aliases))

    def get_with_alias(self, key: int):
        return self._get_with(key, selectinload(Author.aliases))

class AliasRepository(BaseRepository[AuthorAlias, AliasCreate, AliasUpdate]):
    model = AuthorAlias