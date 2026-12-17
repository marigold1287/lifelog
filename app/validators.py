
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