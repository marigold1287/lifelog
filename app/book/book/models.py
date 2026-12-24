from app.db import Base, normalize_value, not_blank
from typing import List
from datetime import date
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy import ForeignKey

from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from app.book.work import Work

class Book(Base):
    __tablename__ = "book"
    id: Mapped[int] = mapped_column(primary_key=True)
    work_id: Mapped[int] = mapped_column(ForeignKey("work.id"))
    title: Mapped[str | None] = mapped_column()
    volume: Mapped[str | None] = mapped_column()
    isbn: Mapped[str | None] = mapped_column()
    amazon_asin: Mapped[str | None] = mapped_column()
    ndlbib: Mapped[str | None] = mapped_column()
    registration_date: Mapped[date] = mapped_column(default=date.today)

    work: Mapped["Work"] = relationship(back_populates="books")

    read_dates: Mapped[List["BookReading"]] = relationship(
        back_populates="book",
        cascade="all, delete-orphan",
    )

    @property
    def latest_read_date(self):
        if not self.read_dates:
            return None
        return max(reading.read_date for reading in self.read_dates)

    __table_args__ = (
        not_blank("title", "book", nullable=True),
        not_blank("volume", "book", nullable=True),
        not_blank("isbn", "book", nullable=True),
        not_blank("amazon_asin", "book", nullable=True),
        not_blank("ndlbib", "book", nullable=True),
    )
    
class BookReading(Base):
    __tablename__ = "book_reading"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"))
    read_date: Mapped[date] = mapped_column()

    book: Mapped["Book"] = relationship(back_populates="read_dates")
