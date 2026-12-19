"""Series and parallel RLC resonance calculations (ideal lumped components)."""

import math

import numpy as np


def _positive(**values):
    for name, value in values.items():
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive.")


def series_resonance(resistance, inductance, capacitance):
    """Return ideal series-RLC resonance frequency, Q and half-power bandwidth."""
    _positive(R=resistance, L=inductance, C=capacitance)
    omega0 = 1.0 / math.sqrt(inductance * capacitance)
    frequency = omega0 / (2.0 * math.pi)
    q_factor = omega0 * inductance / resistance
    bandwidth_hz = resistance / (2.0 * math.pi * inductance)
    return {
        "resonant_frequency_hz": frequency,
        "angular_resonant_frequency_rad_s": omega0,
        "quality_factor": q_factor,
        "bandwidth_hz": bandwidth_hz,
        "lower_half_power_hz": max(0.0, frequency - bandwidth_hz / 2.0),
        "upper_half_power_hz": frequency + bandwidth_hz / 2.0,
    }


def series_impedance(resistance, inductance, capacitance, frequency_hz):
    _positive(R=resistance, L=inductance, C=capacitance, frequency=frequency_hz)
    omega = 2.0 * math.pi * frequency_hz
    return complex(resistance, omega * inductance - 1.0 / (omega * capacitance))


def series_frequency_response(resistance, inductance, capacitance,
                              start_hz, stop_hz, points=500):
    """Return frequency, impedance magnitude and phase arrays."""
    _positive(R=resistance, L=inductance, C=capacitance,
              start_frequency=start_hz, stop_frequency=stop_hz)
    if stop_hz <= start_hz:
        raise ValueError("Stop frequency must exceed start frequency.")
    if not isinstance(points, int) or not 2 <= points <= 10000:
        raise ValueError("Points must be an integer between 2 and 10000.")
    frequencies = np.geomspace(start_hz, stop_hz, points)
    omega = 2.0 * np.pi * frequencies
    impedance = resistance + 1j * (omega * inductance - 1.0 / (omega * capacitance))
    return frequencies, np.abs(impedance), np.angle(impedance, deg=True)


def parallel_resonance(inductance, capacitance, coil_resistance=None):
    """Ideal LC resonance; optional approximate high-Q parallel tank Q.

    With coil_resistance supplied, Q ≈ omega0*L/R and equivalent parallel
    resistance ≈ (omega0*L)^2/R. These are high-Q approximations.
    """
    _positive(L=inductance, C=capacitance)
    omega0 = 1.0 / math.sqrt(inductance * capacitance)
    result = {
        "resonant_frequency_hz": omega0 / (2.0 * math.pi),
        "angular_resonant_frequency_rad_s": omega0,
    }
    if coil_resistance is not None:
        _positive(coil_resistance=coil_resistance)
        result["quality_factor_approx"] = omega0 * inductance / coil_resistance
        result["parallel_resistance_approx_ohm"] = (omega0 * inductance) ** 2 / coil_resistance
    return result
