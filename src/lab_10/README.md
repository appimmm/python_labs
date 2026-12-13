# ЛР10 — Стек, очередь и связный список


| Операция | Сложность |
|---|---|
| Добавление в стек на list | O(1) амортизированно |
| Извлечение с конца стека на list | O(1) амортизированно |
| Просмотр вершины и проверка пустоты | O(1) |
| Добавление и извлечение в очереди на deque | O(1) |
| Просмотр начала deque и проверка пустоты | O(1) |
| Удаление или вставка в начале list | O(n) |
| Вставка в начало связного списка | O(1) |
| Добавление в конец связного списка без указателя на хвост | O(n) |
| Поиск узла по индексу или значению | O(n) |
| Разворот связного списка | O(n) |
| Проверка скобок | O(n) времени, O(n) дополнительной памяти |

## Функции

| Функция | Назначение |
|---|---|
| stack_push | Добавляет элемент на вершину |
| stack_pop | Удаляет и возвращает вершину |
| stack_peek | Возвращает вершину без удаления |
| stack_is_empty | Проверяет пустоту стека |
| queue_enqueue | Добавляет элемент в конец очереди |
| queue_dequeue | Удаляет и возвращает первый элемент |
| queue_peek | Возвращает первый элемент без удаления |
| queue_is_empty | Проверяет пустоту очереди |
| is_balanced | Проверяет скобки одним проходом со стеком |
| ll_from_list | Создаёт связный список из обычного |
| ll_to_list | Собирает значения узлов в обычный список |
| ll_length | Считает узлы |
| ll_prepend | Добавляет узел в начало |
| ll_append | Добавляет узел в конец |
| ll_insert | Вставляет узел по индексу |
| ll_remove | Удаляет первое вхождение значения |
| ll_reverse | Разворачивает ссылки на месте |
| ll_repr | Возвращает строковое представление |

Функции, которые могут изменить голову связного списка, возвращают её. Результат нужно присваивать переменной head.

## Код

### structures.py

```python
"""Стек на list, очередь на deque и проверка скобок."""
from collections import deque
from typing import Any

def stack_push(st, item) -> None:
    """Добавляет элемент на вершину стека."""
    st.append(item)
def stack_pop(st) -> Any:
    """Удаляет и возвращает вершину. Для пустого стека вызывает IndexError."""
    if not st:
        raise IndexError("Нельзя извлечь элемент: стек пуст")
    return st.pop()
def stack_peek(st) -> Any | None:
    """Возвращает вершину без удаления или None для пустого стека."""
    if not st:
        return None
    return st[-1]
def stack_is_empty(st) -> bool:
    """Проверяет, пуст ли стек."""
    return not st
def queue_enqueue(q, item) -> None:
    """Добавляет элемент в конец очереди."""
    q.append(item)
def queue_dequeue(q) -> Any:
    """Удаляет и возвращает первый элемент. Для пустой очереди вызывает IndexError."""
    if not q:
        raise IndexError("Нельзя извлечь элемент: очередь пуста")
    return q.popleft()
def queue_peek(q) -> Any | None:
    """Возвращает первый элемент без удаления или None для пустой очереди."""
    if not q:
        return None
    return q[0]
def queue_is_empty(q) -> bool:
    """Проверяет, пуста ли очередь."""
    return not q
def is_balanced(s: str) -> bool:
    """Проверяет баланс (), [] и {} одним проходом со стеком."""
    st = []
    pairs = {")": "(", "]": "[", "}": "{"}
    for char in s:
        if char in "([{":
            stack_push(st, char)
        elif char in pairs:
            if stack_is_empty(st):
                return False
            if stack_pop(st) != pairs[char]:
                return False
    return stack_is_empty(st)
```

### linked_list.py

```python
"""Узел и функции односвязного списка."""

class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next
def ll_from_list(values) -> Node | None:
    """Создаёт связный список, сохраняя порядок значений."""
    head = None
    tail = None
    for value in values:
        node = Node(value)
        if head is None:
            head = node
        else:
            tail.next = node
        tail = node
    return head
def ll_to_list(head) -> list:
    """Возвращает значения узлов обычным списком."""
    values = []
    cur = head
    while cur is not None:
        values.append(cur.value)
        cur = cur.next
    return values
def ll_length(head) -> int:
    """Считает количество узлов проходом от головы."""
    count = 0
    cur = head
    while cur is not None:
        count += 1
        cur = cur.next
    return count
def ll_prepend(head, value) -> Node:
    """Добавляет узел в начало за O(1), возвращает новую голову."""
    return Node(value, head)
def ll_append(head, value) -> Node:
    """Добавляет узел в конец, возвращает голову."""
    node = Node(value)
    if head is None:
        return node
    cur = head
    while cur.next is not None:
        cur = cur.next
    cur.next = node
    return head
def ll_insert(head, idx: int, value) -> Node:
    """Вставляет узел по индексу от 0 до длины включительно."""
    if idx < 0:
        raise IndexError("Индекс вставки вне диапазона")
    if idx == 0:
        return ll_prepend(head, value)
    prev = head
    for _ in range(idx - 1):
        if prev is None:
            raise IndexError("Индекс вставки вне диапазона")
        prev = prev.next
    if prev is None:
        raise IndexError("Индекс вставки вне диапазона")
    prev.next = Node(value, prev.next)
    return head
def ll_remove(head, value) -> Node | None:
    """Удаляет первое вхождение значения. Если его нет — ValueError."""
    if head is None:
        raise ValueError(f"Значение не найдено: {value}")
    if head.value == value:
        return head.next
    prev = head
    cur = head.next
    while cur is not None:
        if cur.value == value:
            prev.next = cur.next
            return head
        prev = cur
        cur = cur.next
    raise ValueError(f"Значение не найдено: {value}")
def ll_reverse(head) -> Node | None:
    """Разворачивает связи на месте, возвращает новую голову."""
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev
def ll_repr(head) -> str:
    """Возвращает строку вида [1] -> [2] -> None."""
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    parts.append("None")
    return " -> ".join(parts)
```

### bench.py

```python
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
```

## Примеры использования

Запуск интерпретатора с функциями стека и очереди:

```powershell
python -i -m src.lab_10.structures
```

```python
st = []
stack_push(st, 10)
stack_push(st, 20)
print(stack_pop(st))  # 20

q = deque()
queue_enqueue(q, 10)
queue_enqueue(q, 20)
print(queue_dequeue(q))  # 10

print(is_balanced("([]{})"))  # True
print(is_balanced("([)]"))    # False
```

![Стек и очередь](../../images/lab_10/01_stack_queue.png)

Запуск интерпретатора с функциями связного списка:

```powershell
python -i -m src.lab_10.linked_list
```

```python
head = ll_from_list([1, 2, 3])
print(ll_repr(head))
head = ll_reverse(head)
print(ll_repr(head))
```

```text
[1] -> [2] -> [3] -> None
[3] -> [2] -> [1] -> None
```

![Операции и разворот списка](../../images/lab_10/03_linked_list.png)

## Бенчмарки

```powershell
python -m src.lab_10.bench
```

Замеры выполнены через timeit на 10 000 и 100 000 операциях. Подготовка очередей не включена во время удаления. Для вставок обе структуры первоначально пусты.

Каждое время в таблице относится ко всем n операциям. Последний столбец — отношение времени list ко времени другой структуры.

![Таблица замеров](../../images/lab_10/05_bench.png)

[Результаты CSV](../../data/lab_10/bench.csv)

## Выводы

При list.pop(0) оставшиеся элементы сдвигаются, поэтому одно удаление занимает O(n). Полное опустошение списка требует O(n²) работы. У deque удаление слева занимает O(1), поэтому n удалений требуют O(n). На больших объёмах это даёт преимущество deque; конкретное отношение времени показано в таблице.

ll_prepend создаёт один узел и связывает его с прежней головой, поэтому время одной вставки не растёт пропорционально длине списка: её сложность O(1). Однако суммарное время n вставок растёт как O(n). У list.insert(0, x) каждый раз сдвигаются существующие элементы, и n вставок требуют O(n²) работы. На небольших объёмах на результат также влияют затраты на создание узлов и вызовы функций.

## Проверки и ошибки

Для пустого стека и очереди peek возвращает None. Извлечение из пустой структуры вызывает IndexError.

ll_insert допускает индексы от 0 до длины включительно. Отрицательный индекс и индекс больше длины вызывают IndexError.

ll_remove удаляет первое совпадение. Если значения нет, вызывает ValueError.

is_balanced игнорирует символы, не являющиеся скобками. Пустая строка считается правильной.

![Проверка скобок и ошибки стека и очереди](../../images/lab_10/02_brackets_errors.png)

![Граничные случаи и ошибки связного списка](../../images/lab_10/04_linked_errors.png)