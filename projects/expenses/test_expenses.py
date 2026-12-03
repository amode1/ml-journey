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


def write_csv(tmp_path, text):
    path = tmp_path / "data.csv"
    path.write_text(text, encoding="utf-8")
    return path


SAMPLE = (
    "date,category,amount,note\n"
    "2026-11-01,еда,450.50,обед\n"
    "2026-11-01,транспорт,62,метро\n"
    "2026-11-02,еда,1200,продукты\n"
    "2026-11-03,учёба,990,курс\n"
    "2026-11-03,еда,abc,ошибка в сумме\n"
    "2026-11-04,транспорт,-50,отрицательная сумма\n"
    "2026-11-05,развлечения,800,кино\n"
)


SAMPLE1 = (
    "date,category,note\n"
    "2026-11-01,еда,обед\n"
    "2026-11-01,транспорт,метро\n"
    "2026-11-02,еда,продукты\n"
    "2026-11-03,учёба,курс\n"
    "2026-11-03,еда,ошибка в сумме\n"
    "2026-11-04,транспорт,отрицательная сумма\n"
    "2026-11-05,развлечения,кино\n"
)


SAMPLE2 = "date,category,amount,note\n2026-11-01,еда\n"


def test_from_csv_collects_errors(tmp_path):
    path = write_csv(tmp_path, SAMPLE)

    book, errors = ExpenseBook.from_csv(path)

    assert len(book) == 5
    assert len(errors) == 2
    assert errors[0].startswith("строка 6")
    assert errors[1].startswith("строка 7")


def test_from_csv_missing_file(tmp_path):
    path = tmp_path / "nope.csv"
    with pytest.raises(FileNotFoundError):
        ExpenseBook.from_csv(path)


def test_from_csv_header_only(tmp_path):
    path = write_csv(tmp_path, "date,category,amount,note\n")

    book, errors = ExpenseBook.from_csv(path)

    assert len(book) == 0
    assert len(errors) == 0


def test_from_csv_empty_file(tmp_path):
    path = write_csv(tmp_path, "")

    with pytest.raises(DataError):
        ExpenseBook.from_csv(path)


def test_from_csv_missing_column(tmp_path):
    path = write_csv(tmp_path, SAMPLE1)

    with pytest.raises(DataError, match="amount"):
        ExpenseBook.from_csv(path)


def test_from_csv_short_row(tmp_path):
    path = write_csv(tmp_path, SAMPLE2)

    book, errors = ExpenseBook.from_csv(path)

    assert len(book) == 0
    assert len(errors) == 1


def test_iter(book):
    assert list(book) == [
        Expense(date(2026, 11, 1), "еда", 450.5),
        Expense(date(2026, 11, 1), "транспорт", 62),
        Expense(date(2026, 11, 2), "еда", 1200),
        Expense(date(2026, 11, 3), "учёба", 990),
    ]


def test_csv_roundtrip(book, tmp_path):
    path = tmp_path / "out.csv"

    book.to_csv(path)
    loaded, errors = ExpenseBook.from_csv(path)

    assert errors == []
    assert list(loaded) == list(book)


def test_add_increases_len_and_total():
    b = ExpenseBook()

    b.add(Expense(date(2026, 11, 1), "еда", 100))
    b.add(Expense(date(2026, 11, 2), "транспорт", 50))

    assert len(b) == 2
    assert b.total() == pytest.approx(150)


@pytest.mark.parametrize("k", [0, -1])
def test_top_categories_non_positive_k(book, k):
    assert book.top_categories(k) == []


def test_between_selects_right_expenses(book):
    week = book.between(date(2026, 11, 1), date(2026, 11, 2))

    assert len(week) == 3
    assert week.total() == pytest.approx(450.5 + 62 + 1200)  # учёба 3 ноября не попала


def test_between_single_day(book):
    day = book.between(date(2026, 11, 3), date(2026, 11, 3))

    assert len(day) == 1
    assert next(iter(day)).category == "учёба"


def test_between_reversed_period_raises(book):
    with pytest.raises(ValueError):
        book.between(date(2026, 11, 3), date(2026, 11, 1))


def test_csv_roundtrip_special_chars(tmp_path):
    book = ExpenseBook(
        [
            Expense(date(2026, 11, 1), "еда", 100, 'обед, кофе и "чай"'),
        ]
    )
    path = tmp_path / "out.csv"

    book.to_csv(path)
    loaded, errors = ExpenseBook.from_csv(path)

    assert errors == []
    assert list(loaded) == list(book)
