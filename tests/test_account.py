from app.asset.models import Account, AccountType


def make_account_model(**overrides) -> Account:
    defaults = {
        "name": "foobar",
        "type": AccountType.EXPENSE,
        "currency": "JPY",
        "tax_key": None,
        "sort_order": 0,
        "parent_id": None,
    }

    defaults.update(overrides)

    return Account(**defaults)

def test_create(session):
    record = make_account_model()
    session.add(record)

    session.flush()

    assert isinstance(record.id, int)

def test_create_tax_accounts(account_repo, create_tax_accounts):
    records = account_repo.get_all()

    assert len(records) == 7