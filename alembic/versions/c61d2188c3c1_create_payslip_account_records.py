"""create payslip account records

Revision ID: c61d2188c3c1
Revises: 30f292d90c63
Create Date: 2026-11-30 18:11:11.348020

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c61d2188c3c1'
down_revision: Union[str, Sequence[str], None] = '30f292d90c63'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


from pathlib import Path
import json
import datetime as dt

PWD = Path(__file__).parent

records_dir = PWD.parent / "records"

with open(records_dir / "payslip_accounts.json") as f:
    accounts = json.load(f)


account_table = sa.Table(
    "account",
    sa.MetaData(),
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("name", sa.String(100)),
    sa.Column(
        "type",
        sa.Enum("cash", "bank", "taxable", "nisa", "pension", "card", "expense", "income", "equity",
                name="account_type"),
    ),
    sa.Column("currency", sa.String(3)),
    sa.Column("sort_order", sa.Integer),
    sa.Column("tax_key", sa.String(50)),
    sa.Column("parent_id", sa.Integer),
)

def _get_or_create(conn, name, type_, currency, sort_order, tax_key, parent_id):
    parent_cond = (
        account_table.c.parent_id.is_(None)
        if parent_id is None
        else account_table.c.parent_id == parent_id
    )
    existing = conn.execute(
        sa.select(account_table.c.id).where(
            account_table.c.name == name, parent_cond
        )
    ).scalar()
    if existing is not None:
        return existing

    res = conn.execute(
        account_table.insert().values(
            name=name,
            type=type_,
            currency=currency,
            sort_order=sort_order,
            tax_key=tax_key,
            parent_id=parent_id,
        )
    )
    return res.inserted_primary_key[0]

def upgrade() -> None:
    """Upgrade schema."""
    conn = op.get_bind()

    # これらのアカウントが一つも存在しない場合はサンプルも兼ねてjsonに書き込まれたアカウント情報を登録する
    already_existing = []
    for t in ["payment", "deduction"]:
        existing = conn.execute(
            sa.select(account_table.c.id).where(
                account_table.c.type == t
            )
        ).scalar()
        
        if existing is not None:
            already_existing.append(t)

    for parent_name, value in accounts.items():
        if value["type"] not in already_existing:
            parent_id = _get_or_create(
                conn, parent_name, value["type"], value["currency"],
                value["sort_order"], value.get("tax_key"), None,
            )
            for c in value.get("children", []):
                _get_or_create(
                    conn, c["name"], c["type"], c["currency"],
                    c["sort_order"], c.get("tax_key"), parent_id,
                )


def downgrade() -> None:
    """Downgrade schema."""
    pass
