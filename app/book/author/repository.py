from sqlalchemy.orm import selectinload
from sqlalchemy import select
from app.book.work.models import WorkAuthor, Work
from .schemas import UpdateSchema, CreateSchema, AliasUpdate, AliasCreate
from .models import Author, AuthorAlias
from app.commons import BaseRepository

class AuthorRepository(BaseRepository[Author, CreateSchema, UpdateSchema]):
    model = Author

    def get_all_with_alias(self):
        return super()._get_list([selectinload(Author.aliases)])

    def get_with_alias(self, key: int):
        return self._get_with(key, [selectinload(Author.aliases)])

    def get_author_works(self, author_id: int) -> list[Work]:
        return list(
            self.session.execute(
                select(Work)
                .join(WorkAuthor, WorkAuthor.work_id == Work.id)
                .where(WorkAuthor.author_id == author_id)
            ).scalars()
        )

class AliasRepository(BaseRepository[AuthorAlias, AliasCreate, AliasUpdate]):
    model = AuthorAlias