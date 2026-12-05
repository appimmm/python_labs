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