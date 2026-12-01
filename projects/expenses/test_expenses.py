from datetime import date

import pytest

from expenses import DataError, Expense, ExpenseBook, parse_row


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


@pytest.fixture
def book():
    return ExpenseBook(
        [
            Expense(date(2026, 11, 1), "еда", 450.5),
            Expense(date(2026, 11, 1), "транспорт", 62),
            Expense(date(2026, 11, 2), "еда", 1200),
            Expense(date(2026, 11, 3), "учёба", 990),
        ]
    )


def test_len_and_total(book):
    assert len(book) == 4
    assert book.total() == pytest.approx(2702.5)


def test_empty_book():
    empty = ExpenseBook()
    assert len(empty) == 0
    assert empty.total() == 0.0
    assert empty.by_category() == {}
    assert empty.top_categories(3) == []


def test_by_category(book):
    assert book.by_category() == pytest.approx(
        {"еда": 1650.5, "транспорт": 62, "учёба": 990}
    )


def test_top_categories(book):
    assert book.top_categories(2) == [("еда", 1650.5), ("учёба", 990)]


def test_top_categories_k_too_big(book):
    assert book.top_categories(10) == [
        ("еда", 1650.5),
        ("учёба", 990),
        ("транспорт", 62),
    ]


def test_top_categories_tie():
    b = ExpenseBook(
        [
            Expense(date(2026, 11, 1), "b", 100),
            Expense(date(2026, 11, 1), "a", 100),
        ]
    )
    assert b.top_categories(2) == [("a", 100), ("b", 100)]


def test_between_inclusive(book):
    week = book.between(date(2026, 11, 1), date(2026, 11, 2))
    assert len(week) == 3


def test_between_keeps_original(book):
    book.between(date(2026, 11, 1), date(2026, 11, 2))
    assert len(book) == 4


def test_init_copies_list():
    items = [Expense(date(2026, 11, 1), "еда", 100)]
    b = ExpenseBook(items)
    items.append(Expense(date(2026, 11, 2), "еда", 50))
    assert len(b) == 1
