import csv
from collections import defaultdict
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


class ExpenseBook:
    """Набор расходов с расчётами."""

    def __init__(self, expenses=None):
        self._expenses = list(expenses) if expenses is not None else []

    def add(self, expense: Expense) -> None:
        self._expenses.append(expense)

    def __len__(self) -> int:
        return len(self._expenses)

    def __iter__(self):
        return iter(self._expenses)

    def total(self) -> float:
        return sum(e.amount for e in self._expenses)

    def by_category(self) -> dict[str, float]:
        totals = defaultdict(float)
        for e in self._expenses:
            totals[e.category] += e.amount
        return dict(totals)

    def top_categories(self, k: int) -> list[tuple[str, float]]:
        if k <= 0:
            return []
        totals = self.by_category()
        res = sorted(totals.items(), key=lambda s: (-s[1], s[0]))
        return res[:k]

    def between(self, start: date, end: date) -> "ExpenseBook":
        if start > end:
            raise ValueError(f"Неверно выбран период: с {start} до {end}")
        return ExpenseBook(e for e in self._expenses if start <= e.day <= end)

    @classmethod
    def from_csv(cls, path) -> tuple["ExpenseBook", list[str]]:
        book = cls()
        errors = []
        with open(path, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            required = {"date", "category", "amount"}
            missing = required - set(reader.fieldnames or [])
            if missing:
                raise DataError(f"в файле нет столбцов: {', '.join(sorted(missing))}")
            for line_no, row in enumerate(reader, 2):
                try:
                    res = parse_row(row)
                except DataError as e:
                    errors.append(f"строка {line_no}: {e}")
                else:
                    book.add(res)
        return book, errors

    def to_csv(self, path) -> None:
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["date", "category", "amount", "note"]
            )
            writer.writeheader()
            for e in self:
                writer.writerow(
                    {
                        "date": e.day.isoformat(),
                        "category": e.category,
                        "amount": e.amount,
                        "note": e.note,
                    }
                )
