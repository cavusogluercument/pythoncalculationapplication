"""Scientific calculations with explicit SI units."""

import math


def _validate(*values: float) -> None:
    if not all(map(math.isfinite, values)):
        raise ValueError("Inputs must be finite.")


def kinetic_energy(mass: float, velocity: float) -> float:
    _validate(mass, velocity)
    if mass < 0:
        raise ValueError("Mass cannot be negative.")
    return 0.5 * mass * velocity**2


def ideal_gas_pressure(moles: float, temperature: float, volume: float) -> float:
    _validate(moles, temperature, volume)
    if moles < 0 or temperature <= 0 or volume <= 0:
        raise ValueError("Require non-negative moles and positive temperature and volume.")
    return moles * 8.314462618 * temperature / volume


def logarithm(value: float, base: float) -> float:
    _validate(value, base)
    if value <= 0 or base <= 0 or base == 1:
        raise ValueError("Invalid logarithm domain.")
    return math.log(value, base)


def sine_degrees(angle: float) -> float:
    _validate(angle)
    return math.sin(math.radians(angle))
