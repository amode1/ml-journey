from dataclasses import dataclass
from datetime import date
from math import isfinite


class DataError(Exception):
    """Ошибка в строке данных."""


@dataclass(frozen=True)
class Expense:
    day: date
    category: str
    amount: float
    note: str = ""


def _field(row: dict, name: str) -> str:
    """Значение поля без пробелов по краям; None (недостающее поле) → ''."""
    value = row.get(name)
    if value is None:
        return ""
    return value.strip()


def parse_row(row: dict) -> Expense:
    """Строка CSV (словарь из DictReader) → Expense; при ошибке — DataError."""
    date_text = _field(row, "date")
    if not date_text:
        raise DataError("дата не указана")
    try:
        day = date.fromisoformat(date_text)
    except ValueError as e:
        raise DataError(f"неверная дата {date_text!r}") from e

    category = _field(row, "category")
    if not category:
        raise DataError("категория не указана")

    amount_text = _field(row, "amount")
    if not amount_text:
        raise DataError("сумма не указана")
    try:
        amount = float(amount_text.replace(",", "."))
    except ValueError as e:
        raise DataError(f"сумма {amount_text!r} не является числом") from e
    if not isfinite(amount):
        raise DataError(f"сумма {amount_text!r} не является конечным числом")
    if amount <= 0:
        raise DataError(f"сумма должна быть больше нуля: {amount_text!r}")

    note = _field(row, "note")
    return Expense(day, category, amount, note)
