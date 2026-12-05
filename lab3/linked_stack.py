"""Стек на однозв'язному списку: вершина є головою списку."""


class Node:
    __slots__ = ("value", "next")

    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node


class LinkedStack:
    def __init__(self):
        self._top = None

    def is_empty(self):
        return self._top is None

    def is_full(self):
        # Фіксованої межі немає; нестача пам'яті спричиняє MemoryError.
        return False

    def push(self, value):
        self._top = Node(value, self._top)

    def pop(self):
        if self.is_empty():
            raise IndexError("Стек порожній.")
        node = self._top
        self._top = node.next
        node.next = None
        return node.value

    def peek(self):
        if self.is_empty():
            raise IndexError("Стек порожній.")
        return self._top.value
