
import os
import pytest
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from dotenv import load_dotenv
from app.db import Base
from app.create_tables import create_tables
from app.asset.models import (
    Account, AccountTaxKeyType, AccountType, 
    Transaction, TxType, 
    Holding, HoldingType, 
    Entry, 
    Price
)
from app.asset.transaction.repository import get_transaction_repository
from app.asset.account.repository import get_account_repository
from app.asset.holding.repository import get_holding_repository
from app.payslip.models import Payslip
from app.payslip.repository import get_repository as get_payslip_repository
from app.asset.holding.repository import get_holding_repository

load_dotenv()

@pytest.fixture(scope="session")
def engine():
    database_url = os.getenv("TEST_DATABASE_URI")
    if database_url is None:
        raise ValueError(".envファイルでTEST_DATABASE_URIを指定してください")

    engine = create_engine(database_url)
    yield engine
    engine.dispose()

@pytest.fixture(scope="session")
def db(engine):
    create_tables(engine)
    print("TABLES_CREATED")
    yield
    Base.metadata.drop_all(engine)
    print("TABLES_DELETED")


@pytest.fixture
def session(db, engine):
    connection = engine.connect()
    transaction = connection.begin()

    session = Session(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def transaction_repo(session):
    return get_transaction_repository(session)

@pytest.fixture
def payslip_repo(session):
    return get_payslip_repository(session)

@pytest.fixture
def account_repo(session):
    return get_account_repository(session)

@pytest.fixture
def holding_repo(session):
    return get_holding_repository(session)



@pytest.fixture
def create_tax_accounts(session):
    account_type_map = {
        AccountTaxKeyType.IDECO: AccountType.PENSION,
        AccountTaxKeyType.UNLISTED_DIVIDEND: AccountType.INCOME,
        AccountTaxKeyType.CARE_MEDICAL_INSURANCE: AccountType.EXPENSE,
        AccountTaxKeyType.FURUSATO_NOZEI: AccountType.EXPENSE,
        AccountTaxKeyType.LIFE_INSURANCE_NEW: AccountType.EXPENSE,
        AccountTaxKeyType.MISC_INCOME: AccountType.INCOME,
        AccountTaxKeyType.WITHHOLDING_TAX: AccountType.EXPENSE,
    }
    for tax_key in AccountTaxKeyType:
        record = Account(
            name=tax_key,
            type=account_type_map[tax_key],
            tax_key=tax_key,
        )
        session.add(record)

    session.commit()

@pytest.fixture
def create_yen_holding_and_price(session):
    holding = Holding(
        name="円",
        type=HoldingType.CASH,
    )
    session.add(holding)
    session.flush()

    price = Price(
        price_date=date(1900, 1, 1),
        price=1.0,
        source="initial",
        holding=holding,
    )
    session.add(price)

    session.commit()


@pytest.fixture
def holding_sample(session):
    record = Holding(
        name="foo",
        type=HoldingType.FUND,
        symbol="253674",
        currency="JPY",
        price_source="ufj",
        price_per_units=10000,
    )

    session.add(record)

    session.commit()

    return record

