"""Варіант 1. Запуск із кореня: python3 lab4/main.py."""

import argparse
from math import isfinite


DEMO_MATRIX = (
    (9.5, 8.0, 7.0, 5.5, 5.5, 5.5, 2.0, -1.0),
    (5.5, 5.5, 5.5, 4.0, 3.0, 2.0, 1.0, 0.0),
    (12.0, 11.0, 10.0, 9.0, 8.0, 7.0, 5.5, 5.5),
    (10.0, 9.0, 8.0, 7.0, 6.0, 5.0, 4.0, 3.0),
    (5.5, 5.5, 5.5, 5.5, 5.5, 5.5, 5.5, 5.5),
    (10.0, 9.0, 8.0, 5.5, 5.5, 5.5, 4.0, 3.0),
    (15.0, 14.0, 13.0, 12.0, 11.0, 10.0, 9.0, 5.5),
    (5.5, 4.5, 3.5, 2.5, 1.5, 0.5, -0.5, -1.5),
)


def binary_search_any(matrix, row, target):
    """Алгоритм № 1: будь-який збіг у рядку за незбільшенням."""
    left = 0
    right = len(matrix[row]) - 1
    steps = 0
    while left <= right:
        middle = left + (right - left) // 2
        value = matrix[row][middle]
        steps += 1
        if value == target:
            return middle, steps
        if value > target:
            left = middle + 1
        else:
            right = middle - 1
    return None, steps


def binary_search_first(matrix, row, target):
    """Алгоритм № 2: найлівіший збіг, напіввідкритий інтервал [left, right)."""
    left = 0
    right = len(matrix[row])
    steps = 0
    while left < right:
        middle = left + (right - left) // 2
        steps += 1
        if matrix[row][middle] > target:
            left = middle + 1
        else:
            right = middle
    if left < len(matrix[row]) and matrix[row][left] == target:
        return left, steps
    return None, steps


def linear_search(matrix, row, target):
    """Еталон для порівняння: перегляд зліва направо до першого збігу."""
    steps = 0
    for column in range(len(matrix[row])):
        steps += 1
        if matrix[row][column] == target:
            return column, steps
    return None, steps


def read_matrix():
    dimensions = input("Введіть m та n (рекомендовано 7–10, для тестів 1–10): ").split()
    if len(dimensions) != 2:
        raise ValueError("Вкажіть два цілі розміри матриці.")
    m, n = map(int, dimensions)
    if not (1 <= m <= 10 and 1 <= n <= 10):
        raise ValueError("Розміри матриці мають бути в межах 1–10.")
    matrix = []
    for row in range(m):
        values = input(f"Рядок {row + 1} ({n} чисел за незбільшенням): ").split()
        if len(values) != n:
            raise ValueError(f"Рядок {row + 1} має містити {n} чисел.")
        values = [float(value) for value in values]
        for column in range(n):
            if not isfinite(values[column]):
                raise ValueError("Усі числа мають бути скінченними.")
            if column > 0 and values[column - 1] < values[column]:
                raise ValueError(f"Рядок {row + 1} не впорядковано за незбільшенням.")
        matrix.append(values)
    return matrix


def print_results(matrix, target, compare=False):
    print(f"Матриця {len(matrix)} × {len(matrix[0])}:")
    for row in matrix:
        print(" ".join(f"{value:7g}" for value in row))
    print(f"\nX = {target:g}. Алгоритм № 1; координати від 1.")
    total_any = 0
    total_first = 0
    total_linear = 0
    for row in range(len(matrix)):
        column, steps = binary_search_any(matrix, row, target)
        total_any += steps
        location = "не знайдено" if column is None else f"({row + 1}, {column + 1})"
        print(f"Рядок {row + 1}: {location}; кроків № 1: {steps}")
        if compare:
            first, first_steps = binary_search_first(matrix, row, target)
            linear, linear_steps = linear_search(matrix, row, target)
            total_first += first_steps
            total_linear += linear_steps
            first_location = "немає" if first is None else f"({row + 1}, {first + 1})"
            linear_location = "немає" if linear is None else f"({row + 1}, {linear + 1})"
            print(f"  № 2: {first_location}, кроків: {first_steps}; "
                  f"лінійний: {linear_location}, кроків: {linear_steps}")
    print(f"Усього кроків № 1: {total_any}")
    if compare:
        print(f"Усього кроків № 2: {total_first}; лінійного: {total_linear}")
        print("Крок = одна ітерація пошуку; фінальна перевірка № 2 не врахована.")


def main():
    parser = argparse.ArgumentParser(description="Пошук у кожному рядку матриці за незбільшенням.")
    parser.add_argument("--demo", action="store_true", help="готова матриця 8 × 8")
    parser.add_argument("--x", type=float, help="шукане число; для --demo типове значення 5.5")
    parser.add_argument("--compare", action="store_true", help="порівняння з алгоритмом № 2 і лінійним пошуком")
    args = parser.parse_args()
    try:
        matrix = DEMO_MATRIX if args.demo else read_matrix()
        if args.x is not None:
            target = args.x
        elif args.demo:
            target = 5.5
        else:
            target = float(input("Введіть X: "))
        if not isfinite(target):
            raise ValueError("X має бути скінченним дійсним числом.")
        print_results(matrix, target, args.compare)
    except ValueError as error:
        print(f"Помилка введення: {error}")
        return 2
    except EOFError:
        print("Помилка введення: недостатньо даних.")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
