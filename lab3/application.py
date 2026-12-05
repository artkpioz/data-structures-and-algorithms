"""Введення, виведення та демонстрація спільні для обох програм."""

import argparse

from lab3.brackets import check_brackets
from lab3.constants import STACK_CAPACITY


def demonstrate(stack_factory):
    stack = stack_factory()
    print("Перевірка принципу LIFO: push(10), push(20), push(30)")
    for value in (10, 20, 30):
        stack.push(value)
    print(f"peek() = {stack.peek()}")
    print(f"pop(): {stack.pop()}, {stack.pop()}, {stack.pop()}")
    print(f"is_empty() = {stack.is_empty()}")
    for name in ("pop", "peek"):
        try:
            getattr(stack, name)()
        except IndexError as error:
            print(f"{name}() на порожньому стеку: {error}")

    for value in range(1, STACK_CAPACITY + 1):
        stack.push(value)
    print(f"Додано {STACK_CAPACITY} елементів; is_full() = {stack.is_full()}")
    try:
        stack.push(STACK_CAPACITY + 1)
    except OverflowError as error:
        print(f"push({STACK_CAPACITY + 1}): {error}")
    else:
        print(f"push({STACK_CAPACITY + 1}): успішно")
    print(f"Вершина після спроби додавання: {stack.peek()}")
    print(f"Вилучено: {stack.pop()}")
    stack.push(200)
    print(f"Повторне додавання після pop: peek() = {stack.peek()}")


def main(stack_factory):
    parser = argparse.ArgumentParser(description="Перевірка вкладення круглих дужок, варіант 1.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--text", help="рядок для перевірки; без параметра вводиться з клавіатури")
    mode.add_argument("--demo", action="store_true", help="демонстрація LIFO, порожнього та заповненого стека")
    args = parser.parse_args()
    try:
        if args.demo:
            demonstrate(stack_factory)
            return 0
        text = args.text if args.text is not None else input("Введіть рядок: ")
        result = check_brackets(text, stack_factory)
    except EOFError:
        print("Помилка: дані не введено.")
        return 2
    except OverflowError:
        print(f"Перевірку не завершено: стек переповнений (місткість {STACK_CAPACITY}).")
        return 2
    except MemoryError:
        print("Перевірку не завершено: недостатньо пам'яті.")
        return 2

    if result.valid:
        print("Дужки вкладено правильно.")
        return 0
    print(f"Перша помилка: позиція {result.position} — {result.reason}.")
    return 1
