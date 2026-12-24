from sqlalchemy.orm import Session
from fastapi import Depends
from app.commons import BaseService, sync_data_and_records
from app.db import get_session
from .models import Publisher
from .schemas import CreateSchema ,UpdateSchema
from .repository import PublisherRepository, AliasRepository, LabelRepository

class PublisherService(BaseService[Publisher, CreateSchema, UpdateSchema]):
    repo: PublisherRepository

    def __init__(self, repo: PublisherRepository, alias_repo: AliasRepository, label_repo: LabelRepository):
        super().__init__(repo)
        self.alias_repo = alias_repo
        self.label_repo = label_repo


    def create(self, data: CreateSchema) -> Publisher:
        new_publisher = self.repo.create(data, {"aliases", "labels"})
        for alias_data in data.aliases:
            self.alias_repo.create(alias_data, publisher=new_publisher)
        for label_data in data.labels:
            self.label_repo.create(label_data, publisher=new_publisher)
        return new_publisher
    
    def update(self, key: int, data: UpdateSchema):
        publisher = self.repo.update(key, data, {"aliases", "labels"})

        sync_data_and_records(
            self.alias_repo,
            {"publisher_id": key},
            data.aliases,
            publisher.aliases,
        )

        sync_data_and_records(
            self.label_repo,
            {"publisher_id": key},
            data.labels,
            publisher.labels,
        )

        return publisher


    def get_all(self):
        return self.repo.get_all_with_alias_and_labels()

    def get(self, key: int):
        return self.repo.get_with_alias_and_labels(key)


def get_publisher_service(session: Session = Depends(get_session)):
    return PublisherService(PublisherRepository(session), AliasRepository(session), LabelRepository(session))
    