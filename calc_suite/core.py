"""Validated calculation functions used by the CLI and tests."""

from __future__ import annotations

import math
from collections.abc import Iterable


def _finite(*values: float) -> None:
    if not all(math.isfinite(value) for value in values):
        raise ValueError("All inputs must be finite numbers.")


def add(a: float, b: float) -> float:
    _finite(a, b)
    return a + b


def subtract(a: float, b: float) -> float:
    _finite(a, b)
    return a - b


def multiply(a: float, b: float) -> float:
    _finite(a, b)
    return a * b


def divide(a: float, b: float) -> float:
    _finite(a, b)
    if b == 0:
        raise ValueError("Division by zero is not allowed.")
    return a / b


def triangle_area(base: float, height: float) -> float:
    _finite(base, height)
    if base <= 0 or height <= 0:
        raise ValueError("Base and height must be greater than zero.")
    return base * height / 2


def hypotenuse(a: float, b: float) -> float:
    _finite(a, b)
    if a <= 0 or b <= 0:
        raise ValueError("Both perpendicular sides must be greater than zero.")
    return math.hypot(a, b)


def quadratic_roots(a: float, b: float, c: float) -> tuple[complex, complex]:
    _finite(a, b, c)
    if a == 0:
        raise ValueError("Coefficient 'a' cannot be zero for a quadratic equation.")
    discriminant = b * b - 4 * a * c
    root = complex(discriminant, 0) ** 0.5
    return ((-b + root) / (2 * a), (-b - root) / (2 * a))


def combinations(n: int, r: int) -> int:
    if isinstance(n, bool) or isinstance(r, bool) or not isinstance(n, int) or not isinstance(r, int):
        raise ValueError("n and r must be integers.")
    if n < 0 or r < 0 or r > n:
        raise ValueError("Require n >= 0 and 0 <= r <= n.")
    return math.comb(n, r)


def half_life_remaining(initial_amount: float, half_life: float, elapsed_time: float) -> float:
    _finite(initial_amount, half_life, elapsed_time)
    if initial_amount < 0 or half_life <= 0 or elapsed_time < 0:
        raise ValueError("Amount and elapsed time must be non-negative; half-life must be positive.")
    return initial_amount * 0.5 ** (elapsed_time / half_life)


def ohms_law_voltage(current: float, resistance: float) -> float:
    _finite(current, resistance)
    if current < 0 or resistance < 0:
        raise ValueError("Current and resistance cannot be negative.")
    return current * resistance


def bmi(weight_kg: float, height_m: float) -> float:
    _finite(weight_kg, height_m)
    if weight_kg <= 0 or height_m <= 0:
        raise ValueError("Weight and height must be greater than zero.")
    return weight_kg / height_m**2


def mean(values: Iterable[float]) -> float:
    numbers = tuple(values)
    if not numbers:
        raise ValueError("At least one value is required.")
    _finite(*numbers)
    return sum(numbers) / len(numbers)
