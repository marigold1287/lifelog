import re
from datetime import date

def date_text_to_date(date_text: str) -> date:
    matched = re.match(r"^([0-9]{4,4})-?([01][0-9])-?([0123][0-9])$", date_text)

    if matched is None:
        raise ValueError(f"{date_text}: 日付はYYYY-mm-ddあるいはYYYYmmdd形式で入力してください")

    year, month, day = [
        int(g)
        for g in matched.groups()
    ]

    return date(year, month, day)

def parse_query_text(text: str) -> list[str]:
    return re.sub(r"[\s,]+", " ", text).strip().split(" ")

