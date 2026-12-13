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