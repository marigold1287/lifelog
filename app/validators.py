from typing import Any, Annotated
from pydantic import ValidationError, BaseModel
from app.db import DomainValidationError
from pydantic import BeforeValidator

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



def validate_non_empty_string(value: str, field_name: str = "名前") -> str:
    if not value or not value.strip():
        raise DomainValidationError(f"空文字列や空白のみの{field_name}は登録できません")
    return value.strip()

def normalize_value(value):
    if value is None:
        return None
    try:
        return str(value).strip() or None
    except Exception:
        return value

NonEmptyStr = Annotated[str | None, BeforeValidator(normalize_value)]
