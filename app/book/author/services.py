from sqlalchemy.orm import Session
from fastapi import Depends
from app.commons import BaseService, sync_data_and_records
from app.db import get_session
from .models import Author
from .schemas import CreateSchema ,UpdateSchema
from .repository import AuthorRepository, AliasRepository


class AuthorService(BaseService[Author, CreateSchema, UpdateSchema]):
    repo: AuthorRepository

    def __init__(self, repo: AuthorRepository, alias_repo: AliasRepository):
        super().__init__(repo)
        self.alias_repo = alias_repo

    def create(self, data: CreateSchema) -> Author:
        new_author = self.repo.create(data, {"aliases"})
        for alias_data in data.aliases:
            self.alias_repo.create(alias_data, author=new_author)
        return new_author
    
    def update(self, key: int, data: UpdateSchema):
        author = self.repo.update(key, data, {"aliases"})

        sync_data_and_records(
            self.alias_repo,
            {"author_id": key},
            data.aliases,
            author.aliases,
        )


        return author


    def get_all(self):
        return self.repo.get_all_with_alias()

    def get(self, key: int):
        return self.repo.get_with_alias(key)


def get_author_service(session: Session = Depends(get_session)):
    return AuthorService(AuthorRepository(session), AliasRepository(session))
    