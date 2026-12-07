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
    """Создаёт проверенную запись, преобразуя строковый GPA в число."""
    if not isinstance(d, dict):
        raise ValueError("Student: запись должна быть словарём")
    if set(d) != set(STUDENT_FIELDS):
        raise ValueError("Student: нужны ровно ключи fio, birthdate, group, gpa")
    rec = d.copy()
    if isinstance(rec["gpa"], str):
        try:
            rec["gpa"] = float(rec["gpa"])
        except ValueError:
            raise ValueError("gpa: строка должна содержать число") from None
    return make_student(rec["fio"], rec["birthdate"], rec["group"], rec["gpa"]) 