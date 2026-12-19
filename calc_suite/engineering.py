"""Engineering calculations in SI units."""

import math


def positive(value: float) -> float:
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Enter a positive finite value.")
    return value


def power(voltage: float, current: float) -> float:
    if not all(map(math.isfinite, (voltage, current))):
        raise ValueError("Inputs must be finite.")
    return voltage * current


def parallel_resistance(r1: float, r2: float) -> float:
    return 1 / (1 / positive(r1) + 1 / positive(r2))


def rc_cutoff(resistance: float, capacitance: float) -> float:
    return 1 / (2 * math.pi * positive(resistance) * positive(capacitance))


def lc_resonance(inductance: float, capacitance: float) -> float:
    return 1 / (2 * math.pi * math.sqrt(positive(inductance) * positive(capacitance)))
