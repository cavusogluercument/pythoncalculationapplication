"""Electrical engineering calculations in SI units."""

import math


def positive(*values):
    if not all(math.isfinite(v) and v > 0 for v in values):
        raise ValueError("Inputs must be finite and positive.")


def rlc_impedance(resistance, inductance, capacitance, frequency):
    positive(resistance, inductance, capacitance, frequency)
    omega = 2 * math.pi * frequency
    return complex(resistance, omega * inductance - 1 / (omega * capacitance))


def three_phase_power(voltage, current, power_factor):
    positive(voltage, current)
    if not 0 <= power_factor <= 1:
        raise ValueError("Power factor must be between zero and one.")
    apparent = math.sqrt(3) * voltage * current
    return apparent * power_factor


def transformer_voltage(primary_voltage, primary_turns, secondary_turns):
    positive(primary_voltage, primary_turns, secondary_turns)
    return primary_voltage * secondary_turns / primary_turns


def voltage_divider(voltage, r1, r2):
    positive(r1, r2)
    if not math.isfinite(voltage):
        raise ValueError("Voltage must be finite.")
    return voltage * r2 / (r1 + r2)


def capacitor_energy(capacitance, voltage):
    positive(capacitance)
    if not math.isfinite(voltage):
        raise ValueError("Voltage must be finite.")
    return capacitance * voltage**2 / 2
