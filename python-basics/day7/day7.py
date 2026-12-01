import csv
import json
from pathlib import Path


class DataError(Exception):
    """Ошибка в строке данных."""


def parse_row(row: dict, min_grade: int, max_grade: int) -> dict:
    # вернуть {"name": str, "age": int, "grade": int}
    # если age или grade не число, grade пустой или вне [min_grade, max_grade] —
    # raise DataError с понятным сообщением (используйте raise ... from e там, где ловите ValueError)
    name = (row.get("name") or "").strip()

    age_text = (row.get("age") or "").strip()
    try:
        age = int(age_text)
    except ValueError as e:
        raise DataError(f"возраст '{age_text}' не является числом") from e

    grade_text = (row.get("grade") or "").strip()
    if not grade_text:
        raise DataError("оценка не указана")
    try:
        grade = int(grade_text)
    except ValueError as e:
        raise DataError(f"оценка '{grade_text}' не является числом") from e

    if not (min_grade <= grade <= max_grade):
        raise DataError(f"оценка {grade} вне диапазона {min_grade}..{max_grade}")

    return {"name": name, "age": age, "grade": grade}


def load_config(path: Path) -> dict:
    # прочитать JSON; если файла нет — FileNotFoundError пусть летит дальше,
    # если JSON битый — raise DataError(...) from e
    with open(path, encoding="utf-8") as f:
        try:
            return json.load(f)
        except ValueError as e:
            raise DataError(f"Файл JSON битый: {path} {e}") from e


def load_students(
    path: Path, min_grade: int, max_grade: int
) -> tuple[list[dict], list[str]]:
    # вернуть (хорошие студенты, список сообщений об ошибках вида "строка 4: ...")
    # битые строки НЕ роняют программу, а попадают в список ошибок
    # номер строки — как в файле (заголовок — строка 1); подсказка: enumerate(reader, start=2)
    students = []
    errors = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, 2):
            try:
                student = parse_row(row, min_grade, max_grade)
            except DataError as e:
                errors.append(f"строка {line_no}: {e}")
            else:
                students.append(student)
    return students, errors


def main():
    base = Path(__file__).parent
    config = load_config(base / "config.json")
    students, errors = load_students(
        base / "students.csv", config["min_grade"], config["max_grade"]
    )
    report = {
        "count": len(students),
        "average": round(sum(s["grade"] for s in students) / len(students), 2)
        if students
        else 0,
        "errors": errors,
    }
    with open(base / config["output"], "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"Готово: {report['count']} студентов, ошибок: {len(errors)}")


if __name__ == "__main__":
    main()
