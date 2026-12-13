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