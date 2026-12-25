from app.db import Base, not_blank
from typing import List, TYPE_CHECKING
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
if TYPE_CHECKING:
    from app.book.work.models import Work

class Publisher(Base):
    __tablename__ = "publisher"

    __table_args__ = (
        not_blank("name", "publisher"),
        not_blank("yomigana", "publisher", nullable=True),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    yomigana: Mapped[str | None] = mapped_column()

    aliases: Mapped[List["PublisherAlias"]] = relationship(
        back_populates="publisher",
        cascade="all, delete-orphan",
    )
    labels: Mapped[List["Label"]] = relationship(
        back_populates="publisher",
        cascade="all, delete-orphan",
    )

    @property
    def works(self):
        return [work for label in self.labels for work in label.works]

class Label(Base):
    __tablename__ = "label"
    id: Mapped[int] = mapped_column(primary_key=True)
    publisher_id: Mapped[int] = mapped_column(ForeignKey("publisher.id"))
    name: Mapped[str] = mapped_column()

    publisher: Mapped[Publisher] = relationship(back_populates="labels")
    works: Mapped[List["Work"]] = relationship(back_populates="label")

    __table_args__ = (
        UniqueConstraint("publisher_id", "name", name="uq_publisher_label_name"),
        not_blank("name", "label"),
    )

class PublisherAlias(Base):
    __tablename__ = "publisher_alias"
    id: Mapped[int] = mapped_column(primary_key=True)
    publisher_id: Mapped[int] = mapped_column(ForeignKey("publisher.id"))
    alias: Mapped[str] = mapped_column()

    publisher: Mapped[Publisher] = relationship(back_populates="aliases")

    __table_args__ = (
        UniqueConstraint("publisher_id", "alias", name="uq_publisher_alias_publisher_alias"),
        not_blank("alias", "publisher_alias"),
    )
