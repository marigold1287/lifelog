from app.db import Base, not_blank
from typing import List, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, UniqueConstraint

if TYPE_CHECKING:
    from app.book.work.models import WorkAuthor


class Author(Base):
    __tablename__ = "author"

    __table_args__ = (
        not_blank("name", "author"),
        not_blank("yomigana", "author", nullable=True),
        not_blank("note", "author", nullable=True),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column()
    yomigana: Mapped[str | None] = mapped_column()
    note: Mapped[str | None] = mapped_column()

    aliases: Mapped[List["AuthorAlias"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan",
    )

    work_authors: Mapped[List["WorkAuthor"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan",
    )

class AuthorAlias(Base):
    __tablename__ = "author_alias"
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("author.id"))
    alias: Mapped[str] = mapped_column()

    author: Mapped["Author"] = relationship(back_populates="aliases")

    __table_args__ = (
        UniqueConstraint("author_id", "alias", name="uq_author_alias"),
        not_blank("alias", "author_alias"),
    )