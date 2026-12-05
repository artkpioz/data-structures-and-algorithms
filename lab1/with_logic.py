"""Варіант 1: розгалуження з and та or."""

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
    if (x >= -49 and x < -10) or (x > 0 and x <= 10):
        y = 10 * x * x * x + 7 * x / 5 + 2
        print(f"y({x:.12g}) = {y:.12g}")
    elif x > 20:
        y = -x + 9
        print(f"y({x:.12g}) = {y:.12g}")
    else:
        print(f"Функція не визначена для x = {x:.12g}.")
