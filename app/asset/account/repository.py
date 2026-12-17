from fastapi import Depends
from sqlalchemy.orm import Session, selectinload, aliased
from sqlalchemy import select, func
from app.db import get_session
from app.asset.models import Account
from .schemas import InputSchema
from app.commons import BaseRepository

class AccountRepository(BaseRepository[Account, InputSchema, InputSchema]):
    model = Account

    def _base_statement(self):
        Parent = aliased(Account)

        # 親なら自分のid、子なら親のid(=所属グループ)
        group_id = func.coalesce(Account.parent_id, Account.id)

        stmt = (
            select(Account)
            .outerjoin(Parent, Account.parent_id == Parent.id)
            .options(selectinload(Account.parent))
            .order_by(
                Account.type,
                # 親の並び順（親自身ならself、子なら親のsort_order）
                func.coalesce(Parent.sort_order, Account.sort_order),
                # 同順位の親同士が混ざらないようグループidで分離
                group_id,
                # 親(parent_id IS NULL)を先頭、子はその後
                Account.parent_id.is_not(None),
                # 子同士は子のsort_order
                Account.sort_order,
                Account.name,
            )
        )

        return stmt

    def get_all(self) -> list[Account]:
        return self.session.execute(self._base_statement()).scalars().all()

    def get_parents(self, exclude_key: int | None = None) -> list[Account]:
        stmt = select(Account).where(Account.parent_id.is_(None))
        if exclude_key is not None:
            stmt = stmt.where(Account.id != exclude_key)
        stmt = stmt.order_by(Account.type, Account.sort_order, Account.name)
        return self.session.execute(stmt).scalars().all()
    
    def get_leafs(self) -> list[Account]:
        """ツリーの末端だけを返す。
        - 子を持たない親（単独の親）
        - 子（parent_id が入っているもの）
        """
        Child = aliased(Account)

        has_children = (
            select(Child.id)
            .where(Child.parent_id == Account.id)
            .exists()
        )

        stmt = self._base_statement().where(~has_children)

        return self.session.execute(stmt).scalars().all()

def get_account_repository(session: Session = Depends(get_session)) -> AccountRepository:
    return AccountRepository(session)