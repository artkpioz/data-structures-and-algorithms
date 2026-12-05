"""Перевірки: python3 -m unittest lab4.test_lab4 -v."""

import itertools
from pathlib import Path
import subprocess
import sys
import unittest

from lab4.main import (
    DEMO_MATRIX,
    binary_search_any,
    binary_search_first,
    linear_search,
)


ROOT = Path(__file__).resolve().parents[1]


def run_program(*args, input_text=None):
    return subprocess.run(
        [sys.executable, str(ROOT / "lab4" / "main.py"), *args],
        input=input_text, text=True, capture_output=True, timeout=5, cwd=ROOT,
    )


class SearchTests(unittest.TestCase):
    def test_demo_positions_and_step_counts(self):
        expected_any = (3, 1, 6, None, 3, 3, 7, 0)
        expected_first = (3, 0, 6, None, 0, 3, 7, 0)
        total_any = total_first = total_linear = 0
        for row in range(8):
            any_column, steps_any = binary_search_any(DEMO_MATRIX, row, 5.5)
            first_column, steps_first = binary_search_first(DEMO_MATRIX, row, 5.5)
            linear_column, steps_linear = linear_search(DEMO_MATRIX, row, 5.5)
            self.assertEqual(any_column, expected_any[row])
            self.assertEqual(first_column, expected_first[row])
            self.assertEqual(linear_column, expected_first[row])
            total_any += steps_any
            total_first += steps_first
            total_linear += steps_linear
        self.assertEqual((total_any, total_first, total_linear), (18, 27, 34))

    def test_all_small_nonincreasing_rows_against_reference(self):
        alphabet = (-1.0, -0.5, 0.0, 0.5, 1.0)
        targets = (-2.0, -1.0, -0.75, -0.5, 0.0, 0.5, 0.75, 1.0, 2.0)
        for size in range(11):
            for values in itertools.combinations_with_replacement(alphabet, size):
                row = tuple(reversed(values))
                matrix = (row,)
                for target in targets:
                    expected = row.index(target) if target in row else None
                    for search in (binary_search_any, binary_search_first):
                        column, steps = search(matrix, 0, target)
                        self.assertLessEqual(steps, size.bit_length())
                        if expected is None:
                            self.assertIsNone(column, (row, target))
                        elif search is binary_search_first:
                            self.assertEqual(column, expected, (row, target))
                        else:
                            self.assertIsNotNone(column, (row, target))
                            self.assertEqual(row[column], target)

    def test_search_does_not_change_matrix(self):
        matrix = [list(row) for row in DEMO_MATRIX]
        original = [row.copy() for row in matrix]
        for target in (5.5, 100, -100, 4.5):
            for row in range(len(matrix)):
                for search in (binary_search_any, binary_search_first, linear_search):
                    search(matrix, row, target)
        self.assertEqual(matrix, original)

    def test_search_uses_index_access_without_copying_rows(self):
        class IndexOnlyRow:
            def __len__(self):
                return 8

            def __getitem__(self, index):
                if not isinstance(index, int):
                    raise AssertionError("Копіювання зрізом заборонене")
                return DEMO_MATRIX[1][index]

            def __iter__(self):
                raise AssertionError("Пошук не повинен копіювати або обходити весь рядок")

        matrix = (IndexOnlyRow(),)
        self.assertEqual(binary_search_any(matrix, 0, 5.5)[0], 1)
        self.assertEqual(binary_search_first(matrix, 0, 5.5)[0], 0)


class CommandLineTests(unittest.TestCase):
    def test_demo_and_comparison(self):
        result = run_program("--demo", "--compare")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn("Матриця 8 × 8", result.stdout)
        self.assertIn("Рядок 2: (2, 2)", result.stdout)
        self.assertIn("№ 2: (2, 1)", result.stdout)
        self.assertIn("Усього кроків № 1: 18", result.stdout)
        self.assertIn("Усього кроків № 2: 27; лінійного: 34", result.stdout)

    def test_absence_outside_and_inside_value_range(self):
        for target in ("100", "-100", "5.25"):
            result = run_program("--demo", "--x", target, "--compare")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.count("не знайдено"), 8)

    def test_interactive_small_matrix_and_example_file(self):
        inputs = (
            "1 1\n1.25\n1.25\n",
            "2 3\n2 1.25 -1\n4 1.25 0\n1.25\n",
            (ROOT / "lab4" / "input_example.txt").read_text(),
        )
        for text in inputs:
            result = run_program(input_text=text)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertIn("(1,", result.stdout)

    def test_invalid_input_is_handled(self):
        invalid = (
            "", "0 8\n", "11 8\n", "2\n", "a b\n", "1 2\n3\n",
            "1 2\n1 2\n0\n", "1 1\nabc\n0\n", "1 1\nnan\n0\n",
            "1 1\ninf\n0\n", "1 1\n1\nnan\n", "1 1\n1\nabc\n",
            "1 1\n1\n", "1 1\n1\ninf\n",
        )
        for text in invalid:
            with self.subTest(input=text):
                result = run_program(input_text=text)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertIn("Помилка введення:", result.stdout)
        result = run_program("--demo", "--x", "nan")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
