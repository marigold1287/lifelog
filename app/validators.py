
from typing import Any
from pydantic import ValidationError, BaseModel

def filter_records[T: BaseModel](records: Any, model: type[T]) -> Any | list[T]:
    if not isinstance(records, list):
        return records

    filtered = []
    for record in records:
        try:
            validated = model.model_validate(record)
        except ValidationError as e:
            continue
        filtered.append(validated)
    return filtered

def deduplicate_records(records, field_name: str):
    if not isinstance(records, list):
        return records

    seen = set()
    unique_records = []

    for record in records:
        value = getattr(record, field_name)
        if value not in seen:
            seen.add(value)
            unique_records.append(record)

    return unique_records
