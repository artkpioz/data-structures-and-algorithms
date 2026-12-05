"""Варіант 1: розгалуження без and, or та not."""

from math import isfinite


try:
    x = float(input("Введіть x: "))
    if isfinite(x) == 0:
        raise ValueError
except ValueError:
    print("Помилка: введіть скінченне дійсне число.")
except EOFError:
    print("Помилка: дані не введено.")
else:
    if x < -49:
        branch = 0
    elif x < -10:
        branch = 1
    elif x <= 0:
        branch = 0
    elif x <= 10:
        branch = 1
    elif x <= 20:
        branch = 0
    else:
        branch = 2

    if branch == 1:
        y = 10 * x * x * x + 7 * x / 5 + 2
        print(f"y({x:.12g}) = {y:.12g}")
    elif branch == 2:
        y = -x + 9
        print(f"y({x:.12g}) = {y:.12g}")
    else:
        print(f"Функція не визначена для x = {x:.12g}.")
