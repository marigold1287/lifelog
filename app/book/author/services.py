from sqlalchemy.orm import Session
from fastapi import Depends
from app.commons import BaseService, create_id_model_mapper, sync_data_and_records
from app.db import NotFoundError, get_session
from .models import Author, AuthorAlias
from .schemas import CreateSchema ,UpdateSchema, AliasUpdate
from .repository import AuthorRepository, AliasRepository


class AuthorService(BaseService[Author, CreateSchema, UpdateSchema]):
    repo: AuthorRepository

    def __init__(self, repo: AuthorRepository, alias_repo: AliasRepository):
        super().__init__(repo)
        self.alias_repo = alias_repo

    def sync_data_and_records(self, parent_key_map: dict[str, int], incoming_data: list[AliasUpdate] , records: list[AuthorAlias]) -> None:
        existing = create_id_model_mapper(records)
        incoming = create_id_model_mapper(incoming_data, lambda d: d.id is not None)

        unknown = incoming.keys() - existing.keys()
        if unknown:
            raise NotFoundError("この著者に属さないエイリアスが含まれています")

        # aliasを使ってkeyの名前がidになるようにして、excludeにidを入れれば共通化できそう...

        # 削除
        for key in existing.keys() - incoming.keys():
            self.alias_repo.delete(key)

        # 更新
        for key, data in incoming.items():
            self.alias_repo.update(key, data)

        # 新規
        for data in (d for d in incoming_data if d.id is None):
            self.alias_repo.create(data, **parent_key_map)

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


    def get_all_with_alias(self):
        return self.repo.get_all_with_alias()

    def get_with_alias(self, key: int):
        return self.repo.get_with_alias(key)

    def get_author_works(self, author_id: int):
        return self.repo.get_author_works(author_id)


def get_author_service(session: Session = Depends(get_session)):
    return AuthorService(AuthorRepository(session), AliasRepository(session))
    