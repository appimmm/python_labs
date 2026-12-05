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