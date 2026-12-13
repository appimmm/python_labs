"""Сравнение очередей и вставки в начало через timeit."""
import timeit
from collections import deque
from pathlib import Path
from src.lab_04.io_txt_csv import write_csv
from src.lab_10.linked_list import ll_prepend

ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "data" / "lab_10" / "bench.csv"
def bench_queue(n):
    """Измеряет n удалений из начала list и deque."""
    lst = list(range(n))
    dq = deque(range(n))
    seconds_list = timeit.timeit(lambda: lst.pop(0), number=n)
    seconds_deque = timeit.timeit(lambda: dq.popleft(), number=n)
    assert not lst and not dq
    return seconds_list, seconds_deque
def bench_prepend(n):
    """Измеряет n вставок в начало list и связного списка."""
    lst = []
    head = None

    def prepend():
        nonlocal head
        head = ll_prepend(head, 1)

    seconds_list = timeit.timeit(lambda: lst.insert(0, 1), number=n)
    seconds_linked = timeit.timeit(prepend, number=n)
    return seconds_list, seconds_linked
def main():
    """Выводит таблицу и сохраняет результаты в CSV."""
    rows = []
    print(f"{'Операция':<18} {'n':>8} {'list, с':>12} {'Структура':>10} {'Время, с':>12} {'list/другая':>12}", flush=True)
    for task, fn, other in (("Удаление начала", bench_queue, "deque"), ("Вставка начала", bench_prepend, "ll")):
        for n in (10_000, 100_000):
            seconds_list, seconds_other = fn(n)
            ratio = seconds_list / seconds_other if seconds_other else None
            ratio_text = f"{ratio:.2f}" if ratio is not None else "—"
            print(f"{task:<18} {n:>8} {seconds_list:>12.6f} {other:>10} {seconds_other:>12.6f} {ratio_text:>12}", flush=True)
            rows.append((task, n, f"{seconds_list:.9f}", other, f"{seconds_other:.9f}", ratio_text))
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    write_csv(rows, CSV_PATH, header=("operation", "n", "list_seconds", "other_impl", "other_seconds", "ratio"))
    print(f"\nРезультаты сохранены: {CSV_PATH}")

if __name__ == "__main__":
    main()