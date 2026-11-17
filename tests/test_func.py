from app.func import parse_query_text, date_text_to_date
import pytest

@pytest.mark.parametrize("date_text", ["20261115", "2026-12-15", "2025-11-13"])
def test_date_text_to_date_ok(date_text):
    assert date_text_to_date(date_text) is not None


@pytest.mark.parametrize("date_text", ["2026-31-45", "hoge"])
def test_date_text_to_date_invalid(date_text):
    with pytest.raises(ValueError):
        date_text_to_date(date_text)

@pytest.mark.parametrize(
    "text, length",
    [
        ("foo, bar, hoge", 3),
        ("foobar", 1),
        ("foo bar　hoge", 3),
    ]
)
def test_parse_query_text(text: str, length: int):
    parsed = parse_query_text(text)

    assert len(parsed) == length
    