import unittest

from src.lab1.calculator import(
    add,
    subtract,
    multiply,
    divide,
    modulo,
    square_root,
    square,
)

class CalculatorTestCase(unittest.TestCase):
    """Тесты для проверки работы калькулятора."""

    def test_add(self) -> None:
        """Тест операции сложения."""
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(-1, 1), 0)

    def test_subtract(self) -> None:
        """Тест операции вычитания."""
        self.assertEqual(subtract(5, 3), 2)
        self.assertEqual(subtract(3, 5), -2)

    def test_multiply(self) -> None:
        """Тест операции умножения."""
        self.assertEqual(multiply(4, 3), 12)
        self.assertEqual(multiply(-2, 3), -6)

    def test_divide(self) -> None:
        """Тест операции деления."""
        self.assertEqual(divide(10, 2), 5)
        with self.assertRaises(ValueError):
            divide(5, 0)

    def test_modulo(self) -> None:
        """Тест операции остатка от деления."""
        self.assertEqual(modulo(5, 2), 1)
        self.assertEqual(modulo(10, 3), 1)
        with self.assertRaises(ValueError):
            modulo(5, 0)

    def test_square_root(self) -> None:
        """Тест извлечения квадратного корня."""
        self.assertEqual(square_root(9), 3.0)
        self.assertEqual(square_root(0), 0.0)
        with self.assertRaises(ValueError):
            square_root(-4)

    def test_square(self) -> None:
        """Тест возведения в квадрат."""
        self.assertEqual(square(4), 16)
        self.assertEqual(square(-3), 9)
        self.assertEqual(square(0), 0)


if __name__ == "__main__":
    unittest.main()