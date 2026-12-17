from sqlalchemy.orm import Session
from sqlalchemy import select, func, extract
from dataclasses import dataclass
from fastapi import Depends
from typing import Annotated
from app.db import get_session
from .schemas import UpdateSchema, CreateSchema
from .models import Payslip
from app.commons import BaseRepository

@dataclass
class YearlyTotal:
    nenshu: int = 0
    tsukin_teate: int = 0
    shakai_hoken_ryo: int = 0
    shotoku_zei: int = 0


class Repository(BaseRepository[Payslip, CreateSchema, UpdateSchema]):
    model = Payslip

    def get_latest(self) -> Payslip | None:
        return self.session.execute(
            select(Payslip)
            .order_by(Payslip.date.desc())
            .limit(1)
        ).scalar_one_or_none()

    def get_total_for_tax_calculate(self) -> dict[Annotated[int, "year"], YearlyTotal]:
        year = extract("year", Payslip.date)
        stmt = (
            select(
                year.label("year"),
                func.sum(Payslip.total_shikyu).label("nenshu"),
                func.sum(Payslip.tsukin_teate).label("tsukin_teate"),
                func.sum(Payslip.kenko_hoken + Payslip.kosei_nenkin + Payslip.koyo_hoken + Payslip.kodomo_shienkin).label("shakai_hoken_ryo"),
                func.sum(Payslip.shotoku_zei).label("shotoku_zei"),
            )
            .group_by(year)
            .order_by(year)
        )

        return {
            row["year"]: YearlyTotal(
                nenshu=row["nenshu"],
                tsukin_teate=row["tsukin_teate"],
                shakai_hoken_ryo=row["shakai_hoken_ryo"],
                shotoku_zei=row["shotoku_zei"],
            )    
            for row in self.session.execute(stmt).mappings().all()
        }


def get_repository(session: Session = Depends(get_session)) -> Repository:
    return Repository(session)

