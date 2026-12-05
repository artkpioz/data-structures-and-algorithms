"""Стек на масиві фіксованого розміру без append та list.pop."""

from lab3.constants import STACK_CAPACITY


class ArrayStack:
    def __init__(self, capacity=STACK_CAPACITY):
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("Місткість стека має бути додатним цілим числом.")
        self._data = [None] * capacity
        self._top = -1

    def is_empty(self):
        return self._top == -1

    def is_full(self):
        return self._top + 1 == len(self._data)

    def push(self, value):
        if self.is_full():
            raise OverflowError("Стек переповнений.")
        self._top += 1
        self._data[self._top] = value

    def pop(self):
        if self.is_empty():
            raise IndexError("Стек порожній.")
        value = self._data[self._top]
        self._data[self._top] = None
        self._top -= 1
        return value

    def peek(self):
        if self.is_empty():
            raise IndexError("Стек порожній.")
        return self._data[self._top]
