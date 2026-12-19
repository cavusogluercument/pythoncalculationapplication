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


def step_response(numerator, denominator, duration=10, count=600):
    """Simulate a proper continuous-time transfer function."""
    from scipy import signal

    analyze(numerator, denominator, count=2)
    if not np.isfinite(duration) or duration <= 0 or not 2 <= count <= 10000:
        raise ValueError("Invalid simulation interval or sample count.")
    num = np.trim_zeros(np.asarray(numerator, dtype=float), "f")
    den = np.asarray(denominator, dtype=float)
    if len(num) > len(den):
        raise ValueError("Step response requires a proper transfer function.")
    time = np.linspace(0, duration, count)
    return signal.step((num if num.size else [0], den), T=time)


def nyquist(numerator, denominator, lower=0.1, upper=10000, count=600):
    result = analyze(numerator, denominator, lower, upper, count)
    s = 2j * np.pi * result["frequency"]
    with np.errstate(all="ignore"):
        response = np.polyval(numerator, s) / np.polyval(denominator, s)
    return response


def impulse_response(numerator, denominator, duration=10, count=600):
    from scipy import signal

    analyze(numerator, denominator, count=2)
    if not np.isfinite(duration) or duration <= 0 or not 2 <= count <= 10000:
        raise ValueError("Invalid simulation interval or sample count.")
    num = np.trim_zeros(np.asarray(numerator, dtype=float), "f")
    if len(num) >= len(denominator):
        raise ValueError("Impulse response requires a strictly proper transfer function.")
    return signal.impulse((num if num.size else [0], denominator),
                          T=np.linspace(0, duration, count))


def step_metrics(time, response, final_value):
    """Estimate metrics from a sampled zero-initial-state step response."""
    time, response = np.asarray(time), np.asarray(response)
    if not np.isfinite(final_value) or final_value == 0:
        raise ValueError("A finite nonzero steady-state value is required.")
    normalized = response / final_value
    low = np.flatnonzero(normalized >= 0.1)
    high = np.flatnonzero(normalized >= 0.9)
    outside = np.flatnonzero(np.abs(normalized - 1) > 0.02)
    index = int(outside[-1] + 1) if outside.size else 0
    return {
        "rise_time": float(time[high[0]] - time[low[0]]) if low.size and high.size else None,
        "settling_time": float(time[index]) if index < len(time) else None,
        "overshoot_percent": float(max(0, (np.max(normalized) - 1) * 100)),
    }


def pid_closed_loop(numerator, denominator, kp, ki, kd):
    """Ideal PID with unity negative feedback; return polynomial coefficients."""
    analyze(numerator, denominator, count=2)
    if not np.isfinite([kp, ki, kd]).all():
        raise ValueError("PID gains must be finite.")
    controller = [kd, kp, ki] if ki else [kd, kp]
    controller_den = [1, 0] if ki else [1]
    num = np.polymul(numerator, controller)
    den = np.polyadd(np.polymul(denominator, controller_den), num)
    if not np.any(den):
        raise ValueError("Degenerate closed-loop denominator.")
    return np.trim_zeros(num, "f") if np.any(num) else np.array([0.0]), np.trim_zeros(den, "f")


def root_locus(numerator, denominator, gains):
    """Sample roots of D(s)+K*N(s) for nonnegative gains."""
    analyze(numerator, denominator, count=2)
    gains = np.asarray(gains, dtype=float)
    if gains.ndim != 1 or not np.isfinite(gains).all() or np.any(gains < 0):
        raise ValueError("Gains must be a finite nonnegative vector.")
    return [np.roots(np.polyadd(denominator, gain*np.asarray(numerator))) for gain in gains]
