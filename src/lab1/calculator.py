"""
Модуль калькулятора
"""

import math


def add(a: float, b: float) -> float:
    """Сложение"""
    return a + b


def subtract(a: float, b: float) -> float:
    """Вычитание"""
    return a - b


def multiply(a: float, b: float) -> float:
    """Умножение"""
    return a * b


def divide(a: float, b: float) -> float:
    """Деление"""
    if b == 0:
        raise ValueError("Деление на ноль невозможно.")
    return a / b


def modulo(a: float, b: float) -> float:
    """Остаток от деления."""
    if b == 0:
        raise ValueError("Деление на ноль невозможно")
    return a % b


def square_root(a: float) -> float:
    """Квадратный корень из числа."""
    if a < 0:
        raise ValueError("Нельзя извлечь квадратный корень из отрицательного числа.")
    return math.sqrt(a)


def square(a: float) -> float:
    """Возведение числа в квадрат."""
    return a**2
