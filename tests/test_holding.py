from app.asset.models import Holding, HoldingType
from app.asset.holding.schemas import InputSchema, HoldingSummarySchema
from app.asset.holding.services import get_stats, to_response_schema
from app.asset.price.fetch_prices import fetch_holding_prices
import pytest

def test_create(holding_repo):
    record = holding_repo.create(
        InputSchema(
            name="Yen",
            type=HoldingType.CASH,
            symbol=None,
            currency="JPY",
            price_source=None,
            price_per_units=1,
        )
    )

    assert isinstance(record.id, int)

@pytest.mark.external
@pytest.mark.asyncio
async def test_fetch_price(holding_sample, session):
    result = await fetch_holding_prices(session)

    assert len(result.get("success")) == 1

def test_get_stats_without_any_transaction(holding_sample, holding_repo):
    holdings = holding_repo.get_all()

    assert holdings.__len__() == 1

    holding_summaries = holding_repo.get_holding_summaries()

    assert holding_summaries.__len__() == 0

    summary_by_id = {summary.id: summary for summary in holding_summaries}

    stats_of_holdings = {
        holding.id: get_stats(summary_by_id[holding.id], None)
        for holding in holdings
        if holding.id in summary_by_id
    }

    responses = [
        to_response_schema(holdings, stats_of_holdings.get(holdings.id))
        for holdings in holdings
    ]

    assert responses[0].acquisition_cost == 0
    assert responses[0].current_value is None

    assert responses.__len__() == 1

    
# def test_calculate_stats(holding_repo, holding_sample):
#     records = holding_repo.get_all()


#     assert False