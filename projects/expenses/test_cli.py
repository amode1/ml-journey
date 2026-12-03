import pytest

from cli import main

SAMPLE = """date,category,amount,note
2026-11-01,еда,100,
2026-11-02,учёба,200,
2026-11-03,еда,50,
2026-11-04,такси,abc,
"""

HEADER_ONLY = "date,category,amount,note\n"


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
    assert out.index(row("учёба", 200)) < out.index(row("еда", 150))  # порядок


def test_default_top_is_3(csv_path, capsys):
    code = main([csv_path])
    out = capsys.readouterr().out

    assert code == 0
    assert "Топ-2 категорий:" in out


def test_top_larger_than_categories(csv_path, capsys):
    code = main([csv_path, "--top", "10"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Топ-2 категорий:" in out
    assert "Топ-10" not in out


def test_period_filter(csv_path, capsys):
    code = main([csv_path, "--start", "2026-11-02", "--end", "2026-11-03"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Всего: 250.00" in out
    assert row("учёба", 200) in out
    assert row("еда", 50) in out


def test_same_start_and_end(csv_path, capsys):
    code = main([csv_path, "--start", "2026-11-02", "--end", "2026-11-02"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Всего: 200.00" in out
    assert "Топ-1 категорий:" in out


def test_only_end(csv_path, capsys):
    code = main([csv_path, "--end", "2026-11-01"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Всего: 100.00" in out
    assert "Топ-1 категорий:" in out
    assert row("еда", 100) in out


def test_only_start_after_all_data(csv_path, capsys):
    code = main([csv_path, "--start", "2030-01-01"])
    out = capsys.readouterr().out

    assert code == 0
    assert "Всего: 0.00" in out
    assert "Нет расходов за выбранный период" in out
    assert "Топ-" not in out


def test_header_only_file(tmp_path, capsys):
    path = write_csv(tmp_path, HEADER_ONLY)
    code = main([path])
    out = capsys.readouterr().out

    assert code == 0
    assert "Загружено: 0 расходов, ошибок: 0" in out
    assert "Всего: 0.00" in out
    assert "Нет расходов за выбранный период" in out


def test_start_after_end(csv_path, capsys):
    with pytest.raises(SystemExit) as exc:
        main([csv_path, "--start", "2026-11-05", "--end", "2026-11-01"])

    captured = capsys.readouterr()
    assert exc.value.code == 2
    assert "--start не может быть позже --end" in captured.err
    assert captured.out == ""  # файл даже не читался


def test_bad_period_checked_before_file(tmp_path, capsys):
    missing = str(tmp_path / "nope.csv")

    with pytest.raises(SystemExit) as exc:
        main([missing, "--start", "2026-11-05", "--end", "2026-11-01"])

    err = capsys.readouterr().err
    assert exc.value.code == 2
    assert "Файл не найден" not in err


@pytest.mark.parametrize(
    "top",
    [
        pytest.param("0", id="zero"),
        pytest.param("-1", id="negative"),
    ],
)
def test_bad_top(csv_path, capsys, top):
    with pytest.raises(SystemExit) as exc:
        main([csv_path, "--top", top])

    assert exc.value.code == 2
    assert "--top" in capsys.readouterr().err


@pytest.mark.parametrize(
    "args",
    [
        pytest.param(["--start", "01.11.2026"], id="start_not_iso"),
        pytest.param(["--end", "2026-13-01"], id="end_bad_month"),
        pytest.param(["--top", "abc"], id="top_not_int"),
    ],
)
def test_bad_argument_values(csv_path, capsys, args):
    with pytest.raises(SystemExit) as exc:
        main([csv_path, *args])

    assert exc.value.code == 2
    assert capsys.readouterr().out == ""


def test_missing_path_argument(capsys):
    with pytest.raises(SystemExit) as exc:
        main([])

    assert exc.value.code == 2
    assert "path" in capsys.readouterr().err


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
