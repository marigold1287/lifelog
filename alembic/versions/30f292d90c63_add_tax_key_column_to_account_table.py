"""add tax_key column to account table

Revision ID: 30f292d90c63
Revises: dcc8108b420c
Create Date: 2026-11-18 14:53:04.140822

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '30f292d90c63'
down_revision: Union[str, Sequence[str], None] = 'dcc8108b420c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


NAME_TO_KEY: dict[str, str] = {
    "iDeCo": "ideco",
    "配当金(非上場)": "unlisted_dividend",
    "源泉徴収": "withholding_tax",
    "雑所得": "misc_income",
    "ふるさと納税": "furusato_nozei",
    "新生命保険料": "life_insurance_new",
    "介護医療保険料": "care_medical_insurance",
}

def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "account",
        sa.Column("tax_key", sa.String(length=50), nullable=True),
    )
    op.create_index("ix_account_tax_key", "account", ["tax_key"])

    conn = op.get_bind()
    for name, key in NAME_TO_KEY.items():
        result = conn.execute(
            sa.text("UPDATE account SET tax_key = :key WHERE name = :name"),
            {"key": key, "name": name},
        )
        if result.rowcount == 0:
            print(f"[warn] 勘定 '{name}' が見つからず tax_key={key} を付与できませんでした")
        elif result.rowcount > 1:
            print(f"[warn] 勘定 '{name}' が {result.rowcount} 件に付与されました (key={key})")




def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_account_tax_key", table_name="account")
    op.drop_column("account", "tax_key")
