# ЛР8 — Модель данных без классов

## Код

### models.py

```python
"""Модель Student: словарь с фиксированными полями."""
from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")

def validate_student(rec: dict) -> None:
    """Проверяет ключи и значения записи. При ошибке вызывает ValueError."""
    if not isinstance(rec, dict):
        raise ValueError("Student: запись должна быть словарём")
    if set(rec) != set(STUDENT_FIELDS):
        raise ValueError("Student: нужны ровно ключи fio, birthdate, group, gpa")
    if not isinstance(rec["fio"], str) or not rec["fio"].strip():
        raise ValueError("fio: нужна непустая строка")
    if not isinstance(rec["group"], str) or not rec["group"].strip():
        raise ValueError("group: нужна непустая строка")
    if not isinstance(rec["birthdate"], str):
        raise ValueError("birthdate: нужна строка YYYY-MM-DD")
    try:
        birth = date.fromisoformat(rec["birthdate"])
    except ValueError:
        raise ValueError("birthdate: нужна существующая дата YYYY-MM-DD") from None
    if birth.isoformat() != rec["birthdate"]:
        raise ValueError("birthdate: нужен формат YYYY-MM-DD")
    if birth > date.today():
        raise ValueError("birthdate: дата рождения не может быть в будущем")
    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("gpa: нужно число int или float, не bool")
    if not 0 <= gpa <= 5:
        raise ValueError("gpa: значение должно быть от 0 до 5")

def make_student(fio, birthdate, group, gpa) -> dict:
    """Создаёт проверенную запись, убирает крайние пробелы и приводит GPA к float."""
    rec = {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    validate_student(rec)
    rec["fio"] = rec["fio"].strip()
    rec["group"] = rec["group"].strip()
    rec["gpa"] = float(rec["gpa"])
    return rec

def student_age(rec: dict, today=None) -> int:
    """Возвращает число полных лет на указанную дату."""
    validate_student(rec)
    if today is None:
        today = date.today()
    if type(today) is not date:
        raise ValueError("today: нужен объект datetime.date")
    birth = date.fromisoformat(rec["birthdate"])
    if today < birth:
        raise ValueError("today: дата расчёта раньше рождения")
    age = today.year - birth.year
    if (today.month, today.day) < (birth.month, birth.day):
        age -= 1
    return age

def format_student(rec: dict) -> str:
    """Возвращает фамилию с инициалами, группу, возраст и средний балл."""
    validate_student(rec)
    parts = rec["fio"].split()
    short_name = parts[0]
    if len(parts) > 1:
        initials = "".join(part[0].upper() + "." for part in parts[1:])
        short_name += " " + initials
    age = student_age(rec)
    return f"{short_name} ({rec['group'].strip()}), {age} лет, GPA {rec['gpa']:.2f}"

def student_to_dict(rec: dict) -> dict:
    """Проверяет запись и возвращает отдельную копию для сериализации."""
    validate_student(rec)
    return rec.copy()

def student_from_dict(d: dict) -> dict:
    """Проверяет словарь и создаёт новую запись Student с GPA типа float."""
    validate_student(d)
    return make_student(d["fio"], d["birthdate"], d["group"], d["gpa"])
```

### serialize.py

```python
"""Сохранение и загрузка студентов в JSON. Политика ошибок: strict."""
import json
from pathlib import Path
from src.lab_08.models import student_to_dict, student_from_dict

def students_to_json(students: list[dict], path) -> None:
    """Проверяет список студентов и сохраняет JSON в UTF-8."""
    if not isinstance(students, list):
        raise ValueError("students: нужен список записей")
    data = []
    for number, rec in enumerate(students, start=1):
        try:
            data.append(student_to_dict(rec))
        except ValueError as error:
            raise ValueError(f"Запись {number}: {error}") from error
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

def students_from_json(path) -> list[dict]:
    """Загружает JSON-массив. Первая битая запись вызывает ValueError."""
    path = Path(path)
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Некорректный JSON: {error.msg}, строка {error.lineno}") from error
    if not isinstance(data, list):
        raise ValueError("JSON: на верхнем уровне должен быть массив")
    students = []
    for number, item in enumerate(data, start=1):
        try:
            students.append(student_from_dict(item))
        except ValueError as error:
            raise ValueError(f"Запись {number}: {error}") from error
    return students
```

### demo.py

```python
"""Демонстрация модели Student и проверки требований ЛР8."""
from datetime import date, timedelta
from pathlib import Path
from src.lab_08.models import STUDENT_FIELDS, make_student, validate_student, student_age, format_student, student_to_dict, student_from_dict
from src.lab_08.serialize import students_to_json, students_from_json

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "lab_08"
def check_model():
    """Проверяет возраст, копирование, тип GPA и отклонение неверных записей."""
    student = make_student(" Иванов Иван Иванович ", "2007-09-20", " БИВТ-26-6-1 ", 4)
    assert set(student) == set(STUDENT_FIELDS)
    assert student["fio"] == "Иванов Иван Иванович"
    assert student["group"] == "БИВТ-26-6-1"
    assert type(student["gpa"]) is float
    assert student_age(student, date(2026, 9, 19)) == 18
    assert student_age(student, date(2026, 9, 20)) == 19
    copy = student_to_dict(student)
    assert copy == student and copy is not student
    copy["gpa"] = 5.0
    assert student["gpa"] == 4.0
    restored = student_from_dict(student)
    assert restored == student and restored is not student
    for gpa in (0, 5):
        valid = make_student("Иванов Иван", "2007-09-20", "Группа", gpa)
        validate_student(valid)
    bad_cases = []
    for field, value in (("fio", " "), ("group", ""), ("birthdate", "2003-02-30"), ("birthdate", "20070920"), ("birthdate", (date.today() + timedelta(days=1)).isoformat()), ("gpa", -1), ("gpa", 7), ("gpa", True), ("gpa", "4.3"), ("gpa", float("nan"))):
        bad = student.copy()
        bad[field] = value
        bad_cases.append(bad)
    missing = student.copy()
    del missing["group"]
    bad_cases.append(missing)
    extra = student.copy()
    extra["course"] = 1
    bad_cases.append(extra)
    bad_cases.append([])
    for bad in bad_cases:
        try:
            validate_student(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Пропущена неверная запись: {bad}")
    print("OK: проверки модели пройдены")
def main():
    """Показывает корректную работу и две ожидаемые ошибки."""
    check_model()
    print("\n1. JSON → записи → JSON → записи")
    students = students_from_json(DATA / "students_input.json")
    for student in students:
        print(format_student(student))
    output_path = DATA / "students_output.json"
    students_to_json(students, output_path)
    restored = students_from_json(output_path)
    assert restored == students
    print("OK: записи после сохранения и загрузки совпадают")
    print(f"Файл создан: {output_path}")
    print("\n2. Загрузка записи с неверной датой")
    try:
        students_from_json(DATA / "students_bad.json")
    except ValueError as error:
        print(f"Ожидаемая ошибка: {error}")
    else:
        raise AssertionError("Неверная дата не вызвала ошибку")
    print("\n3. Создание записи с GPA = 7")
    try:
        make_student("Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-1", 7)
    except ValueError as error:
        print(f"Ожидаемая ошибка: {error}")
    else:
        raise AssertionError("GPA = 7 не вызвал ошибку")
if __name__ == "__main__":
    main()
```

## Структура записи

Student — словарь с четырьмя полями:

- `fio` — непустое ФИО.
- `birthdate` — существующая дата YYYY-MM-DD, не в будущем.
- `group` — непустая группа.
- `gpa` — число от 0 до 5, не bool; при создании приводится к float.

Набор ключей задан константой `STUDENT_FIELDS`. Лишние и отсутствующие ключи запрещены.

## Функции

| Функция | Назначение |
|---|---|
| make_student | Создаёт проверенную запись, убирает крайние пробелы в ФИО и группе, приводит GPA к float |
| validate_student | Проверяет ключи и значения, при ошибке вызывает ValueError |
| student_age | Вычисляет полные годы с учётом дня рождения |
| format_student | Формирует строку с фамилией, инициалами, группой, возрастом и GPA |
| student_to_dict | Возвращает проверенную копию записи |
| student_from_dict | Создаёт новую проверенную запись из словаря |
| students_to_json | Сохраняет список записей в JSON |
| students_from_json | Загружает JSON-массив и проверяет каждую запись |

## Пример использования

```python
from src.lab_08.models import make_student, format_student
from src.lab_08.serialize import students_to_json, students_from_json

student = make_student("Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-1", 4)
print(format_student(student))
students_to_json([student], "data/lab_08/example.json")
students = students_from_json("data/lab_08/example.json")
```

## JSON до и после преобразования

### students_input.json

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2006-12-10",
    "group": "БИВТ-26-6-1",
    "gpa": 4
  }
]
```

### students_output.json

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2006-12-10",
    "group": "БИВТ-26-6-1",
    "gpa": 4.0
  }
]
```

GPA приводится к float: 4 становится 4.0. Остальные данные сохраняются без изменений. JSON записывается в UTF-8 с `ensure_ascii=False` и `indent=2`.

### students_bad.json

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2003-02-30",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  }
]
```

## Обработка ошибок

Выбрана политика **strict**: первая неверная запись вызывает ValueError с номером записи и причиной. Нумерация начинается с 1. Неверные записи не пропускаются.

В demo.py ожидаемые ошибки перехватываются и выводятся в терминал, чтобы показать все примеры за один запуск.

## Запуск

Из корня проекта:

```powershell
python -m src.lab_08.demo
```

## Результаты и скриншот

Проверки модели прошли. Записи после сохранения и повторной загрузки совпали.

Дата `2003-02-30` вызвала ошибку:

```text
Ожидаемая ошибка: Запись 1: birthdate: нужна существующая дата YYYY-MM-DD
```

GPA = 7 вызвал ошибку:

```text
Ожидаемая ошибка: gpa: значение должно быть от 0 до 5
```

На скриншоте показаны успешное сохранение и загрузка, а также обе ожидаемые ошибки.

![Результаты работы и проверки ошибок](../../images/lab_08/demo.png)

## Файлы данных

- [Входной JSON](../../data/lab_08/students_input.json)
- [Выходной JSON](../../data/lab_08/students_output.json)
- [JSON с неверной датой](../../data/lab_08/students_bad.json)