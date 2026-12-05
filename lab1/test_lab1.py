"""Перевірка обох програм: python3 -m unittest discover -s lab1 -v."""

import ast
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent
PROGRAMS = ("without_logic.py", "with_logic.py")
VALUES = (
    "-100", "-49.001", "-49", "-48.999", "-25", "-10.001", "-10",
    "-9.999", "-5", "-0.001", "0", "0.001", "0.5", "5", "9.999",
    "10", "10.001", "15", "19.999", "20", "20.001", "21", "100",
)


def run_program(program, value):
    result = subprocess.run(
        [sys.executable, str(ROOT / program)], input=value, text=True,
        capture_output=True, check=True, timeout=5,
    )
    if result.stderr:
        raise AssertionError(result.stderr)
    return result.stdout


class Lab1Tests(unittest.TestCase):
    def test_intervals_boundaries_and_formulas(self):
        for value in VALUES:
            x = Decimal(value)
            if Decimal(-49) <= x < Decimal(-10) or Decimal(0) < x <= Decimal(10):
                expected = 10 * x ** 3 + 7 * x / 5 + 2
            elif x > Decimal(20):
                expected = -x + 9
            else:
                expected = None
            outputs = []
            for program in PROGRAMS:
                with self.subTest(program=program, x=value):
                    output = run_program(program, value + "\n")
                    outputs.append(output)
                    if expected is None:
                        self.assertIn("Функція не визначена", output)
                    else:
                        actual = Decimal(output.rsplit(" = ", 1)[1].strip())
                        tolerance = max(Decimal("1e-10"), abs(expected) * Decimal("1e-10"))
                        self.assertLessEqual(abs(actual - expected), tolerance)
            self.assertEqual(outputs[0], outputs[1], value)

    def test_invalid_input(self):
        for program in PROGRAMS:
            for value in ("abc\n", "\n", "nan\n", "inf\n", "-inf\n", "1e999\n", "1,5\n"):
                with self.subTest(program=program, input=value):
                    self.assertIn("Помилка: введіть скінченне дійсне число.", run_program(program, value))
            with self.subTest(program=program, input="EOF"):
                self.assertIn("Помилка: дані не введено.", run_program(program, ""))

    def test_required_branching_styles(self):
        first = ast.parse((ROOT / PROGRAMS[0]).read_text())
        second = ast.parse((ROOT / PROGRAMS[1]).read_text())
        self.assertFalse(any(isinstance(node, ast.BoolOp) for node in ast.walk(first)))
        self.assertFalse(any(isinstance(node, ast.Not) for node in ast.walk(first)))
        for node in ast.walk(first):
            if isinstance(node, ast.Compare):
                self.assertEqual(len(node.ops), 1)
        self.assertTrue(any(isinstance(node, ast.And) for node in ast.walk(second)))
        self.assertTrue(any(isinstance(node, ast.Or) for node in ast.walk(second)))


if __name__ == "__main__":
    unittest.main()
