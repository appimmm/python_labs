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