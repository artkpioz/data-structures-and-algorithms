"""Запуск із кореня: python3 -m unittest lab3.test_lab3 -v."""

import itertools
from pathlib import Path
import random
import subprocess
import sys
import unittest
import weakref

from lab3.array_stack import ArrayStack
from lab3.brackets import check_brackets
from lab3.constants import STACK_CAPACITY
from lab3.linked_stack import LinkedStack


ROOT = Path(__file__).resolve().parents[1]
FACTORIES = (ArrayStack, LinkedStack)
CASES = (
    ("", True, None),
    ("текст без дужок", True, None),
    ("()", True, None),
    ("(a + (b * c)) + (d - e)", True, None),
    ("()()", True, None),
    (")(", False, 1),
    ("())(", False, 3),
    ("(()", False, 1),
    ("((", False, 1),
    ("()(a", False, 3),
    ("(()(", False, 1),
    ("()(()", False, 3),
    ("Я)", False, 2),
    ("[{}]", True, None),
)


def run_program(backend, *args, input_text=None):
    return subprocess.run(
        [sys.executable, "-m", f"lab3.{backend}_program", *args],
        input=input_text, text=True, capture_output=True, timeout=5, cwd=ROOT,
    )


class StackTests(unittest.TestCase):
    def test_lifo_and_empty_operations(self):
        for factory in FACTORIES:
            with self.subTest(factory=factory.__name__):
                stack = factory()
                self.assertTrue(stack.is_empty())
                for operation in (stack.pop, stack.peek):
                    with self.assertRaises(IndexError):
                        operation()
                    self.assertTrue(stack.is_empty())
                for value in (10, 20, 30):
                    stack.push(value)
                self.assertEqual(stack.peek(), 30)
                self.assertEqual(stack.peek(), 30)
                self.assertEqual([stack.pop(), stack.pop(), stack.pop()], [30, 20, 10])
                self.assertTrue(stack.is_empty())

    def test_array_overflow_and_reuse(self):
        stack = ArrayStack(3)
        for value in (1, 2, 3):
            stack.push(value)
        self.assertTrue(stack.is_full())
        with self.assertRaises(OverflowError):
            stack.push(4)
        self.assertEqual(stack.peek(), 3)
        self.assertEqual(len(stack._data), 3)
        self.assertEqual(stack.pop(), 3)
        self.assertFalse(stack.is_full())
        stack.push(4)
        self.assertEqual([stack.pop(), stack.pop(), stack.pop()], [4, 2, 1])
        self.assertEqual(stack._data, [None, None, None])

    def test_linked_stack_exceeds_array_capacity(self):
        stack = LinkedStack()
        for value in range(STACK_CAPACITY + 1):
            stack.push(value)
        self.assertFalse(stack.is_full())
        for value in reversed(range(STACK_CAPACITY + 1)):
            self.assertEqual(stack.pop(), value)
        self.assertIsNone(stack._top)

    def test_removed_values_are_released(self):
        class Payload:
            pass

        for factory in FACTORIES:
            with self.subTest(factory=factory.__name__):
                stack = factory()
                value = Payload()
                reference = weakref.ref(value)
                stack.push(value)
                del value
                self.assertIsNotNone(reference())
                stack.pop()
                self.assertIsNone(reference())

    def test_mixed_operations_against_reference(self):
        for factory in (lambda: ArrayStack(7), LinkedStack):
            stack = factory()
            reference = []
            generator = random.Random(61)
            for _ in range(500):
                if generator.randrange(2):
                    value = generator.randrange(100)
                    if stack.is_full():
                        with self.assertRaises(OverflowError):
                            stack.push(value)
                    else:
                        stack.push(value)
                        reference.append(value)
                elif reference:
                    self.assertEqual(stack.pop(), reference.pop())
                else:
                    with self.assertRaises(IndexError):
                        stack.pop()
                self.assertEqual(stack.is_empty(), not reference)
                if reference:
                    self.assertEqual(stack.peek(), reference[-1])


class BracketTests(unittest.TestCase):
    def test_error_positions_and_valid_examples(self):
        for factory in FACTORIES:
            for text, valid, position in CASES:
                with self.subTest(factory=factory.__name__, text=text):
                    result = check_brackets(text, factory)
                    self.assertEqual(result.valid, valid)
                    self.assertEqual(result.position, position)

    def test_all_short_strings_against_balance_oracle(self):
        # Незалежний еталон перевіряє баланс лічильником, без стека.
        for length in range(8):
            for chars in itertools.product("()a", repeat=length):
                text = "".join(chars)
                balance = 0
                valid = True
                for char in text:
                    balance += (char == "(") - (char == ")")
                    if balance < 0:
                        valid = False
                        break
                valid = valid and balance == 0
                for factory in FACTORIES:
                    self.assertEqual(check_brackets(text, factory).valid, valid, text)

    def test_capacity_depends_on_depth(self):
        for factory in FACTORIES:
            self.assertTrue(check_brackets("(" * 100 + ")" * 100, factory).valid)
            self.assertTrue(check_brackets("()" * 1000, factory).valid)
        with self.assertRaises(OverflowError):
            check_brackets("(" * 101 + ")" * 101, ArrayStack)
        self.assertTrue(check_brackets("(" * 101 + ")" * 101, LinkedStack).valid)


class CommandLineTests(unittest.TestCase):
    def test_input_and_error_status(self):
        for backend in ("array", "linked"):
            for args, input_text, code, message in (
                (("--text", "(a+(b*c))"), None, 0, "Дужки вкладено правильно."),
                (("--text", "(()"), None, 1, "позиція 1"),
                (("--text", ""), None, 0, "Дужки вкладено правильно."),
                ((), "Я)\n", 1, "позиція 2"),
                ((), "", 2, "дані не введено"),
            ):
                with self.subTest(backend=backend, args=args, input=input_text):
                    result = run_program(backend, *args, input_text=input_text)
                    self.assertEqual(result.returncode, code, result.stderr)
                    self.assertEqual(result.stderr, "")
                    self.assertIn(message, result.stdout)

    def test_demo_is_handled_and_shows_backend_difference(self):
        for backend in ("array", "linked"):
            result = run_program(backend, "--demo")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertIn("pop(): 30, 20, 10", result.stdout)
            self.assertIn("pop() на порожньому стеку: Стек порожній.", result.stdout)
            self.assertIn("peek() на порожньому стеку: Стек порожній.", result.stdout)
            self.assertIn("peek() = 200", result.stdout)
            expected = "push(101): Стек переповнений." if backend == "array" else "push(101): успішно"
            self.assertIn(expected, result.stdout)

    def test_cli_capacity_limit(self):
        text = "(" * 101 + ")" * 101
        first = run_program("array", "--text", text)
        second = run_program("linked", "--text", text)
        self.assertEqual(first.returncode, 2)
        self.assertIn("Перевірку не завершено", first.stdout)
        self.assertEqual(second.returncode, 0)
        self.assertIn("Дужки вкладено правильно.", second.stdout)


if __name__ == "__main__":
    unittest.main()
