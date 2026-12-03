import argparse
import sys
from datetime import date

from expenses import DataError, ExpenseBook


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Сводка расходов из CSV")
    parser.add_argument("path", help="CSV-файл с расходами")
    parser.add_argument("--top", type=int, default=3, help="сколько категорий показать")
    parser.add_argument(
        "--start", type=date.fromisoformat, help="начало периода, ГГГГ-ММ-ДД"
    )
    parser.add_argument(
        "--end", type=date.fromisoformat, help="конец периода, ГГГГ-ММ-ДД"
    )
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    try:
        book, errors = ExpenseBook.from_csv(args.path)
    except FileNotFoundError:
        print(f"Файл не найден: {args.path}", file=sys.stderr)
        return 1
    except DataError as e:
        print(f"Ошибка в файле: {e}", file=sys.stderr)
        return 1

    print(f"Загружено: {len(book)} расходов, ошибок: {len(errors)}")
    for e in errors:
        print(f"  {e}")

    if args.start is not None or args.end is not None:
        start = args.start if args.start is not None else date.min
        end = args.end if args.end is not None else date.max

        try:
            book = book.between(start, end)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1

    top_categories = book.top_categories(args.top)
    print(f"Всего: {book.total():.2f}")
    print(f"Топ-{len(top_categories)} категорий:")
    for category, amount in top_categories:
        print(f"  {category:<12} {amount:>10.2f}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
