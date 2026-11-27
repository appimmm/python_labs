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