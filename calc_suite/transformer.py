"""Single-phase transformer equivalent-circuit and performance calculations.

All quantities are RMS SI values. Equivalent-circuit impedances must be
referred to the same side. The approximate regulation model assumes a
specified load power factor and uses the usual small-drop approximation.
"""

import math


def _positive(name, value, allow_zero=False):
    valid = math.isfinite(value) and (value >= 0 if allow_zero else value > 0)
    if not valid:
        qualifier = "nonnegative" if allow_zero else "positive"
        raise ValueError(f"{name} must be finite and {qualifier}.")


def turns_ratio(primary_turns, secondary_turns):
    _positive("Primary turns", primary_turns)
    _positive("Secondary turns", secondary_turns)
    return primary_turns / secondary_turns


def ideal_secondary_voltage(primary_voltage, primary_turns, secondary_turns):
    _positive("Primary voltage", primary_voltage)
    return primary_voltage / turns_ratio(primary_turns, secondary_turns)


def equivalent_impedance(resistance, reactance):
    if not math.isfinite(resistance) or resistance < 0:
        raise ValueError("Resistance must be finite and nonnegative.")
    if not math.isfinite(reactance):
        raise ValueError("Reactance must be finite.")
    return complex(resistance, reactance)


def approximate_voltage_regulation(r_eq, x_eq, current, power_factor, load="lagging"):
    """Approximate percentage regulation: I(R cosφ ± X sinφ)/V_rated × 100."""
    _positive("Equivalent resistance", r_eq, allow_zero=True)
    _positive("Equivalent reactance", x_eq, allow_zero=True)
    _positive("Load current", current, allow_zero=True)
    _positive("Rated secondary voltage", 1.0)
    if not 0 <= power_factor <= 1 or not math.isfinite(power_factor):
        raise ValueError("Power factor must be between 0 and 1.")
    if load not in {"lagging", "leading", "unity"}:
        raise ValueError("Load must be lagging, leading or unity.")
    sin_phi = math.sqrt(max(0.0, 1 - power_factor**2))
    reactive_term = 0.0 if load == "unity" else x_eq * sin_phi * (1 if load == "lagging" else -1)
    return current * (r_eq * power_factor + reactive_term)


def voltage_regulation_percent(r_eq, x_eq, current, rated_voltage, power_factor, load="lagging"):
    _positive("Rated voltage", rated_voltage)
    drop = approximate_voltage_regulation(r_eq, x_eq, current, power_factor, load)
    return 100.0 * drop / rated_voltage


def efficiency(output_power, core_loss, copper_loss):
    _positive("Output power", output_power, allow_zero=True)
    _positive("Core loss", core_loss, allow_zero=True)
    _positive("Copper loss", copper_loss, allow_zero=True)
    total_losses = core_loss + copper_loss
    denominator = output_power + total_losses
    return {"efficiency": output_power / denominator if denominator else 0.0,
            "efficiency_percent": 100 * output_power / denominator if denominator else 0.0,
            "total_losses_w": total_losses}


def copper_loss(current, equivalent_resistance):
    _positive("Current", current, allow_zero=True)
    _positive("Equivalent resistance", equivalent_resistance, allow_zero=True)
    return current**2 * equivalent_resistance


def referred_impedance(impedance, turns_ratio_primary_to_secondary):
    _positive("Turns ratio", turns_ratio_primary_to_secondary)
    return complex(impedance) * turns_ratio_primary_to_secondary**2
