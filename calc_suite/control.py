"""Continuous-time linear system frequency response."""

import numpy as np


def analyze(numerator, denominator, lower=0.1, upper=10000, count=600):
    num = np.asarray(numerator, dtype=float)
    den = np.asarray(denominator, dtype=float)
    if num.ndim != 1 or den.ndim != 1 or not num.size or not den.size:
        raise ValueError("Enter polynomial coefficient lists.")
    if not np.isfinite(num).all() or not np.isfinite(den).all() or den[0] == 0:
        raise ValueError("Invalid coefficients or leading denominator coefficient.")
    if not np.isfinite([lower, upper]).all() or not 0 < lower < upper:
        raise ValueError("Frequency bounds must be positive and increasing.")
    if not 2 <= count <= 10000:
        raise ValueError("Invalid sample count.")
    frequency = np.geomspace(lower, upper, count)
    s = 2j * np.pi * frequency
    with np.errstate(all="ignore"):
        response = np.polyval(num, s) / np.polyval(den, s)
        magnitude = 20 * np.log10(np.abs(response))
    poles = np.roots(den)
    return {
        "frequency": frequency,
        "magnitude_db": magnitude,
        "phase_deg": np.rad2deg(np.unwrap(np.angle(response))),
        "poles": poles,
        "stable": bool(np.all(poles.real < 0)),
    }
