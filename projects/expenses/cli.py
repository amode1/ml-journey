import argparse
import sys
from datetime import date

from expenses import DataError, ExpenseBook


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Сводка расходов из CSV")
    parser.add_argument("path", help="CSV-файл с расходами")
    parser.add_argument(
        "--top", type=int, default=3, help="сколько категорий показать (≥ 1)"
    )
    parser.add_argument(
        "--start", type=date.fromisoformat, help="начало периода, ГГГГ-ММ-ДД"
    )
    parser.add_argument(
        "--end", type=date.fromisoformat, help="конец периода, ГГГГ-ММ-ДД"
    )
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.top < 1:
        parser.error("--top должен быть не меньше 1")
    if args.start and args.end and args.start > args.end:
        parser.error("--start не может быть позже --end")

    try:
        book, errors = ExpenseBook.from_csv(args.path)
    except FileNotFoundError:
        print(f"Файл не найден: {args.path}", file=sys.stderr)
        return 1
    except DataError as e:
        print(f"Ошибка в файле: {e}", file=sys.stderr)
        return 1

    print(f"Загружено: {len(book)} расходов, ошибок: {len(errors)}")
    for message in errors:
        print(f"  {message}")

    if args.start or args.end:
        start = args.start or date.min
        end = args.end or date.max
        book = book.between(start, end)

    print(f"Всего: {book.total():.2f}")
    top = book.top_categories(args.top)
    if not top:
        print("Нет расходов за выбранный период")
        return 0

    print(f"Топ-{len(top)} категорий:")
    for category, amount in top:
        print(f"  {category:<12} {amount:>10.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
