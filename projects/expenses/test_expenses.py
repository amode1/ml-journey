from datetime import date

import pytest

from expenses import DataError, Expense, parse_row


def make_row(**changes):
    """Корректная строка; любое поле можно заменить: make_row(amount="abc")."""
    row = {"date": "2026-11-01", "category": "еда", "amount": "450.50", "note": "обед"}
    row.update(changes)
    return row


def test_parse_row_valid():
    expense = parse_row(make_row())
    assert expense == Expense(date(2026, 11, 1), "еда", 450.5, "обед")


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"amount": "abc"}, id="amount_not_number"),
        pytest.param({"amount": "0"}, id="amount_zero"),
        pytest.param({"amount": "-50"}, id="amount_negative"),
        pytest.param({"amount": ""}, id="amount_empty"),
        pytest.param({"amount": None}, id="amount_missing"),
        pytest.param({"amount": "nan"}, id="amount_nan"),
        pytest.param({"amount": "inf"}, id="amount_inf"),
        pytest.param({"date": "2026-13-01"}, id="date_bad_month"),
        pytest.param({"date": "2026-02-29"}, id="date_not_leap_year"),
        pytest.param({"date": "01.11.2026"}, id="date_not_iso"),
        pytest.param({"date": ""}, id="date_empty"),
        pytest.param({"date": None}, id="date_missing"),
        pytest.param({"category": ""}, id="category_empty"),
        pytest.param({"category": "   "}, id="category_spaces"),
        pytest.param({"category": None}, id="category_missing"),
    ],
)
def test_parse_row_invalid(changes):
    with pytest.raises(DataError):
        parse_row(make_row(**changes))


@pytest.mark.parametrize(
    "changes, field, expected",
    [
        pytest.param({"amount": "4540.90"}, "amount", 4540.9, id="amount_valid"),
        pytest.param({"amount": "4320,23"}, "amount", 4320.23, id="amount_comma"),
        pytest.param({"amount": " 12 "}, "amount", 12.0, id="amount_spaces"),
        pytest.param({"date": "2026-12-01"}, "day", date(2026, 12, 1), id="date_valid"),
        pytest.param(
            {"category": "  еда  "}, "category", "еда", id="category_stripped"
        ),
        pytest.param({"note": None}, "note", "", id="note_missing"),
        pytest.param({"note": ""}, "note", "", id="note_empty"),
    ],
)
def test_parse_row_valid_variants(changes, field, expected):
    expense = parse_row(make_row(**changes))
    assert getattr(expense, field) == expected
