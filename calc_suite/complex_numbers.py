"""Complex-number arithmetic, polar conversion and phasor utilities."""

import cmath
import math


def _finite_complex(real, imag):
    value = complex(float(real), float(imag))
    if not (math.isfinite(value.real) and math.isfinite(value.imag)):
        raise ValueError("Real and imaginary parts must be finite.")
    return value


def calculate(real_a, imag_a, real_b=0, imag_b=0, operation="add"):
    a = _finite_complex(real_a, imag_a)
    b = _finite_complex(real_b, imag_b)
    operations = {
        "add": lambda: a + b,
        "subtract": lambda: a - b,
        "multiply": lambda: a * b,
        "divide": lambda: a / b,
    }
    if operation not in operations:
        raise ValueError("Unsupported complex operation.")
    if operation == "divide" and b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return operations[operation]()


def polar_form(real, imag):
    value = _finite_complex(real, imag)
    magnitude, angle = cmath.polar(value)
    return {"real": value.real, "imag": value.imag, "magnitude": magnitude,
            "angle_rad": angle, "angle_deg": math.degrees(angle)}


def from_polar(magnitude, angle_deg):
    magnitude, angle = float(magnitude), float(angle_deg)
    if not math.isfinite(magnitude) or not math.isfinite(angle) or magnitude < 0:
        raise ValueError("Magnitude must be non-negative and inputs finite.")
    return cmath.rect(magnitude, math.radians(angle))


def de_moivre(magnitude, angle_deg, power):
    magnitude, angle, power = float(magnitude), float(angle_deg), int(power)
    if not math.isfinite(magnitude) or not math.isfinite(angle) or magnitude < 0:
        raise ValueError("Magnitude must be non-negative and inputs finite.")
    if not -100 <= power <= 100:
        raise ValueError("Power must be between -100 and 100.")
    if magnitude == 0 and power < 0:
        raise ZeroDivisionError("Zero cannot be raised to a negative power.")
    return cmath.rect(magnitude ** power, math.radians(angle * power))


def nth_roots(real, imag, degree):
    value = _finite_complex(real, imag)
    degree = int(degree)
    if not 1 <= degree <= 32:
        raise ValueError("Root degree must be between 1 and 32.")
    if value == 0:
        return [0j] * degree
    magnitude, angle = cmath.polar(value)
    return [
        cmath.rect(magnitude ** (1 / degree),
                   (angle + 2 * math.pi * k) / degree)
        for k in range(degree)
    ]


def phasor_from_rms(magnitude, angle_deg):
    """Construct an RMS phasor from magnitude and phase angle in degrees."""
    return from_polar(magnitude, angle_deg)
