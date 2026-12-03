import pytest

from cli import main

SAMPLE = """date,category,amount,note
2026-11-01,еда,100,
2026-11-02,учёба,200,
2026-11-03,еда,50,
2026-11-04,такси,abc,
"""

EMPTY = "date,category,amount,note\n"


def write_csv(tmp_path, text):
    path = tmp_path / "data.csv"
    path.write_text(text, encoding="utf-8")
    return str(path)


def row(category, amount):
    """Строка топа в том же формате, что печатает cli.py."""
    return f"  {category:<12} {amount:>10.2f}"


@pytest.fixture
def csv_path(tmp_path):
    return write_csv(tmp_path, SAMPLE)


def test_summary_top2(csv_path, capsys):
    code = main([csv_path, "--top", "2"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Загружено: 3 расходов, ошибок: 1" in out
    assert "  строка 5: сумма 'abc' не является числом" in out
    assert "Всего: 350.00" in out
    assert "Топ-2 категорий:" in out
    assert row("учёба", 200) in out
    assert row("еда", 150) in out


def test_period_filter(csv_path, capsys):
    code = main([csv_path, "--start", "2026-11-02", "--end", "2026-11-03"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Всего: 250.00" in out
    assert row("учёба", 200) in out
    assert row("еда", 50) in out


def test_only_start_after_all_data(csv_path, capsys):
    code = main([csv_path, "--start", "2030-01-01"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Всего: 0.00" in out
    assert "Топ-0 категорий:" in out


def test_only_end(csv_path, capsys):
    code = main([csv_path, "--end", "2026-11-01"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Всего: 100.00" in out
    assert "Топ-1 категорий:" in out
    assert row("еда", 100) in out


def test_top_larger_than_categories(csv_path, capsys):
    code = main([csv_path, "--top", "10"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Топ-2 категорий:" in out
    assert "Топ-10" not in out


def test_empty_file(tmp_path, capsys):
    path = write_csv(tmp_path, EMPTY)
    code = main([path])
    out = capsys.readouterr().out

    assert code == 0
    assert "Загружено: 0 расходов, ошибок: 0" in out
    assert "Всего: 0.00" in out


def test_start_after_end(csv_path, capsys):
    code = main([csv_path, "--start", "2026-11-05", "--end", "2026-11-01"])
    captured = capsys.readouterr()

    assert code == 1
    assert "Неверно выбран период" in captured.err
    assert "Всего" not in captured.out


def test_empty_file_start_after_end(tmp_path, capsys):
    path = write_csv(tmp_path, EMPTY)
    code = main([path, "--start", "2026-11-05", "--end", "2026-11-01"])
    captured = capsys.readouterr()

    assert code == 1
    assert "Неверно выбран период" in captured.err


def test_file_not_found(tmp_path, capsys):
    path = str(tmp_path / "nope.csv")
    code = main([path])
    captured = capsys.readouterr()

    assert code == 1
    assert "Файл не найден" in captured.err
    assert captured.out == ""


def test_missing_column(tmp_path, capsys):
    path = write_csv(tmp_path, "date,category,note\n2026-11-01,еда,\n")
    code = main([path])
    captured = capsys.readouterr()

    assert code == 1
    assert "Ошибка в файле" in captured.err
    assert "amount" in captured.err


def test_bad_date_argument(csv_path, capsys):
    with pytest.raises(SystemExit) as exc:
        main([csv_path, "--start", "01.11.2026"])

    assert exc.value.code == 2
    assert "--start" in capsys.readouterr().err
