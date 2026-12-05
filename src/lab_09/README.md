# ЛР9 — Хранилище студентов в CSV

## Функции

| Функция | Назначение |
|---|---|
| ensure_storage | Создаёт файл с заголовком, если его нет |
| load_students | Читает CSV и проверяет записи |
| save_students | Перезаписывает CSV проверенными записями |
| add_student | Добавляет студента |
| list_students | Возвращает список, при необходимости сортирует по ФИО или GPA |
| find_students | Ищет по подстроке ФИО без учёта регистра |
| remove_student | Удаляет все записи с указанным ФИО |
| update_student | Обновляет первую запись с указанным ФИО |

Каждая функция получает путь к хранилищу первым аргументом. Изменения выполняются по схеме: загрузить → изменить → сохранить.

## Код

### group.py

```python
"""Хранилище студентов в CSV и CRUD-функции."""
import csv
from pathlib import Path
from src.lab_08.models import STUDENT_FIELDS, student_from_dict, student_to_dict, validate_student

def ensure_storage(path) -> None:
    """Создаёт CSV с заголовком, если файла ещё нет."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
            writer.writeheader()

def load_students(path) -> list[dict]:
    """Читает и проверяет CSV. Для отсутствующего файла возвращает пустой список."""
    path = Path(path)
    if not path.exists():
        return []
    students = []
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("CSV: нужен заголовок fio,birthdate,group,gpa")
        for number, row in enumerate(reader, start=1):
            if None in row:
                raise ValueError(f"Запись {number}: лишние значения в строке CSV")
            if any(value is None for value in row.values()):
                raise ValueError(f"Запись {number}: не хватает значений в строке CSV")
            try:
                students.append(student_from_dict(row))
            except ValueError as error:
                raise ValueError(f"Запись {number}: {error}") from error
    return students

def save_students(path, students) -> None:
    """Проверяет все записи и перезаписывает CSV целиком."""
    data = [student_to_dict(student) for student in students]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(data)

def add_student(path, student: dict) -> None:
    """Добавляет проверенную запись в конец хранилища."""
    validate_student(student)
    new_student = student_from_dict(student)
    ensure_storage(path)
    students = load_students(path)
    students.append(new_student)
    save_students(path, students)

def list_students(path, sort_by=None) -> list[dict]:
    """Возвращает записи без сортировки или по возрастанию fio либо gpa."""
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError("sort_by: допустимы только None, fio или gpa")
    students = load_students(path)
    if sort_by is not None:
        students = sorted(students, key=lambda student: student[sort_by])
    return students

def find_students(path, substr: str) -> list[dict]:
    """Находит студентов по подстроке ФИО без учёта регистра."""
    students = load_students(path)
    query = substr.casefold()
    return [student for student in students if query in student["fio"].casefold()]

def remove_student(path, fio: str) -> int:
    """Удаляет все записи с указанным ФИО и возвращает их количество."""
    students = load_students(path)
    remaining = [student for student in students if student["fio"] != fio]
    removed = len(students) - len(remaining)
    if removed:
        save_students(path, remaining)
    return removed

def update_student(path, fio: str, **fields) -> bool:
    """Обновляет первую запись с указанным ФИО после проверки изменений."""
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле: {field}")
    students = load_students(path)
    for index, student in enumerate(students):
        if student["fio"] == fio:
            updated = student.copy()
            updated.update(fields)
            validate_student(updated)
            students[index] = student_from_dict(updated)
            save_students(path, students)
            return True
    return False
```

### cli_students.py

```python
"""Командная строка для работы с хранилищем студентов."""
import argparse
import sys
from src.lab_08.models import make_student, format_student
from src.lab_09.group import add_student, list_students, find_students, remove_student, update_student
def print_students(students) -> None:
    """Выводит студентов по одной записи на строку."""
    if not students:
        print("Студенты не найдены")
    for student in students:
        print(format_student(student))
def main():
    """Разбирает аргументы и выполняет выбранную CRUD-операцию."""
    parser = argparse.ArgumentParser(description="Хранилище студентов в CSV")
    parser.add_argument("--db", default="data/lab_09/students.csv", help="Путь к CSV-хранилищу")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Добавить студента")
    add_parser.add_argument("--fio", required=True, help="ФИО студента")
    add_parser.add_argument("--birthdate", required=True, help="Дата рождения YYYY-MM-DD")
    add_parser.add_argument("--group", required=True, help="Группа")
    add_parser.add_argument("--gpa", required=True, type=float, help="Средний балл от 0 до 5")

    list_parser = subparsers.add_parser("list", help="Вывести студентов")
    list_parser.add_argument("--sort", choices=("fio", "gpa"), help="Поле сортировки")

    find_parser = subparsers.add_parser("find", help="Найти студентов по ФИО")
    find_parser.add_argument("--q", required=True, help="Подстрока ФИО")

    remove_parser = subparsers.add_parser("remove", help="Удалить студентов по ФИО")
    remove_parser.add_argument("--fio", required=True, help="Точное ФИО")

    update_parser = subparsers.add_parser("update", help="Изменить данные студента")
    update_parser.add_argument("--fio", required=True, help="Точное ФИО")
    update_parser.add_argument("--gpa", type=float, help="Новый средний балл")
    update_parser.add_argument("--group", help="Новая группа")
    update_parser.add_argument("--birthdate", help="Новая дата рождения YYYY-MM-DD")

    args = parser.parse_args()
    try:
        if args.command == "add":
            student = make_student(args.fio, args.birthdate, args.group, args.gpa)
            add_student(args.db, student)
            print(f"Добавлен: {student['fio']}")
        elif args.command == "list":
            print_students(list_students(args.db, args.sort))
        elif args.command == "find":
            print_students(find_students(args.db, args.q))
        elif args.command == "remove":
            removed = remove_student(args.db, args.fio)
            print(f"Удалено записей: {removed}")
        elif args.command == "update":
            fields = {}
            for field in ("gpa", "group", "birthdate"):
                value = getattr(args, field)
                if value is not None:
                    fields[field] = value
            if not fields:
                raise ValueError("Укажите хотя бы одно изменение: --gpa, --group или --birthdate")
            if update_student(args.db, args.fio, **fields):
                print(f"Обновлён: {args.fio}")
            else:
                print("Студент не найден")
    except (ValueError, KeyError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0
if __name__ == "__main__":
    sys.exit(main())
```

## Примеры запуска

Команды выполняются из корня проекта.

Добавление студента:

```powershell
python -m src.lab_09.cli_students add --fio "Сидоров Алексей" --birthdate 2007-05-14 --group "БИВТ-26-6-1" --gpa 4.2
```

Список без сортировки и с сортировкой:

```powershell
python -m src.lab_09.cli_students list
python -m src.lab_09.cli_students list --sort gpa
```

Поиск, обновление и удаление:

```powershell
python -m src.lab_09.cli_students find --q "сидоров"
python -m src.lab_09.cli_students update --fio "Сидоров Алексей" --gpa 4.8
python -m src.lab_09.cli_students remove --fio "Сидоров Алексей"
```

## Работа программы

Исходный файл:

![Исходный CSV](../../images/lab_09/01_before.png)

Добавление студента:

![Добавление](../../images/lab_09/02_add.png)
![CSV после добавления](../../images/lab_09/03_after_add.png)

Список с сортировкой по GPA:

![Сортировка](../../images/lab_09/04_sorted.png)

Список без сортировки:

![Список](../../images/lab_09/05_list.png)

Поиск студента:

![Поиск](../../images/lab_09/06_find.png)

Обновление записи:

![Обновление](../../images/lab_09/08_update.png)
![CSV после обновления](../../images/lab_09/09_after_update.png)

Удаление студента:

![Удаление](../../images/lab_09/10_remove.png)
![CSV после удаления](../../images/lab_09/11_after_remove.png)

## Итоговый students.csv

После добавления, обновления и удаления Сидорова остаются исходные записи:

```csv
fio,birthdate,group,gpa
Смирнов Максим Андреевич,2007-03-18,БИВТ-26-6-1,4.6
Кузнецова Мария Олеговна,2006-08-25,БИВТ-26-6-2,3.7
Орлов Дмитрий Сергеевич,2008-02-12,БИВТ-26-6-1,4.1
```

Сортировка меняет порядок вывода, но не порядок строк в файле.

## Ошибки и отсутствие результатов

### Студент не найден

```powershell
python -m src.lab_09.cli_students find --q "НесуществующийСтудент"
```

Вывод: `Студенты не найдены`. Это обычный результат поиска, а не ошибка программы.

![Неудачный поиск](../../images/lab_09/07_not_found.png)

### Неверный GPA

```powershell
python -m src.lab_09.cli_students add --fio "Ошибка Тест" --birthdate 2007-01-01 --group "БИВТ-26-6-1" --gpa 7
```

```text
Ошибка: gpa: значение должно быть от 0 до 5
```

![Ошибка GPA](../../images/lab_09/12_bad_gpa.png)

Ошибки валидации выводятся в stderr, код завершения — 1. Неверные записи не сохраняются. Ошибки синтаксиса команд обрабатывает argparse.