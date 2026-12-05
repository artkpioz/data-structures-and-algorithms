"""Спільна перевірка дужок, незалежна від реалізації стека."""

from dataclasses import dataclass


@dataclass(frozen=True)
class BracketResult:
    valid: bool
    position: int | None = None
    reason: str = ""


def check_brackets(text, stack_factory):
    """Позиції рахуються від 1; символи, крім круглих дужок, ігноруються.

    Якщо закривальних дужок забагато, повертається перша зайва ')'.
    Інакше після кінця рядка повертається найраніша незакрита '('.
    Переповнення стека передається викликачеві як OverflowError.
    """
    stack = stack_factory()
    for position, char in enumerate(text, start=1):
        if char == "(":
            stack.push(position)
        elif char == ")":
            if stack.is_empty():
                return BracketResult(False, position, "зайва закривальна дужка ')'")
            stack.pop()

    if stack.is_empty():
        return BracketResult(True)

    # Остання вилучена позиція — найраніша з незакритих дужок.
    while not stack.is_empty():
        first_unclosed = stack.pop()
    return BracketResult(False, first_unclosed, "незакрита відкривальна дужка '('")
