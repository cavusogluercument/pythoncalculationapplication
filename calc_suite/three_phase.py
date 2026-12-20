"""Balanced and unbalanced three-phase power calculations (RMS, SI units)."""

import math


def _finite_positive(name, value):
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive.")


def power_from_line_values(line_voltage, line_current, power_factor, phase_sequence="ABC"):
    """Balanced three-phase total P, Q, S from line-to-line voltage and line current."""
    _finite_positive("Line voltage", line_voltage)
    _finite_positive("Line current", line_current)
    if not math.isfinite(power_factor) or not -1 <= power_factor <= 1:
        raise ValueError("Power factor must be between -1 and 1.")
    apparent = math.sqrt(3) * line_voltage * line_current
    active = apparent * power_factor
    reactive = math.copysign(math.sqrt(max(0.0, apparent**2 - active**2)), 1 if power_factor >= 0 else -1)
    return {"apparent_va": apparent, "active_w": active, "reactive_var": reactive,
            "power_factor": power_factor, "phase_sequence": phase_sequence}


def star_phase_values(line_voltage, line_current):
    """Balanced star load: phase voltage = line voltage/sqrt(3), phase current = line current."""
    _finite_positive("Line voltage", line_voltage)
    _finite_positive("Line current", line_current)
    return {"phase_voltage_v": line_voltage / math.sqrt(3), "phase_current_a": line_current}


def delta_phase_values(line_voltage, line_current):
    """Balanced delta load: phase voltage = line voltage, phase current = line current/sqrt(3)."""
    _finite_positive("Line voltage", line_voltage)
    _finite_positive("Line current", line_current)
    return {"phase_voltage_v": line_voltage, "phase_current_a": line_current / math.sqrt(3)}


def compensation_capacitance(active_power_w, voltage_v, frequency_hz, pf_initial, pf_target,
                             connection="star"):
    """Ideal balanced capacitor-bank sizing from P(tan(phi1)-tan(phi2)).

    voltage_v is line-to-line RMS voltage. Returns per-phase capacitance.
    """
    _finite_positive("Active power", active_power_w)
    _finite_positive("Voltage", voltage_v)
    _finite_positive("Frequency", frequency_hz)
    if not (0 < pf_initial <= 1 and 0 < pf_target <= 1):
        raise ValueError("Power factors must be in (0, 1].")
    if pf_target < pf_initial:
        raise ValueError("Target power factor must not be lower than initial power factor.")
    if connection not in {"star", "delta"}:
        raise ValueError("Connection must be 'star' or 'delta'.")
    if math.isclose(pf_target, pf_initial, rel_tol=1e-12):
        return {"required_kvar": 0.0, "per_phase_capacitance_f": 0.0,
                "connection": connection}
    tan_initial = math.tan(math.acos(pf_initial))
    tan_target = math.tan(math.acos(pf_target))
    reactive_var = active_power_w * (tan_initial - tan_target)
    omega = 2 * math.pi * frequency_hz
    if connection == "star":
        phase_voltage = voltage_v / math.sqrt(3)
    else:
        phase_voltage = voltage_v
    capacitance = reactive_var / (3 * omega * phase_voltage**2)
    return {"required_kvar": reactive_var / 1000,
            "per_phase_capacitance_f": capacitance, "connection": connection}


def phase_impedances_power(phase_voltages, phase_currents):
    """Complex power per phase for explicitly supplied RMS phasors.

    Inputs are sequences of three complex phase-to-neutral voltages and
    corresponding currents, with passive sign convention.
    """
    if len(phase_voltages) != 3 or len(phase_currents) != 3:
        raise ValueError("Exactly three phase voltage and current phasors are required.")
    powers = []
    for voltage, current in zip(phase_voltages, phase_currents):
        voltage, current = complex(voltage), complex(current)
        if not all(math.isfinite(v) for v in (voltage.real, voltage.imag, current.real, current.imag)):
            raise ValueError("Phasors must contain finite values.")
        powers.append(voltage * current.conjugate())
    total = sum(powers)
    apparent = abs(total)
    return {"phase_complex_va": powers, "total_complex_va": total,
            "active_w": total.real, "reactive_var": total.imag,
            "apparent_va": apparent,
            "power_factor": total.real / apparent if apparent else 1.0}



def phase_sequence_phasors(line_voltage, phase_sequence="ABC"):
    """Return balanced positive/negative sequence phase-to-neutral RMS phasors.

    For a positive-sequence ABC system, phase A is the reference at 0 degrees.
    The supplied voltage is line-to-line RMS.
    """
    _finite_positive("Line voltage", line_voltage)
    if phase_sequence not in {"ABC", "ACB"}:
        raise ValueError("Phase sequence must be ABC or ACB.")
    phase_voltage = line_voltage / math.sqrt(3)
    sign = -1 if phase_sequence == "ABC" else 1
    return {
        "A": complex(phase_voltage, 0),
        "B": phase_voltage * complex(math.cos(sign * 2 * math.pi / 3),
                                     math.sin(sign * 2 * math.pi / 3)),
        "C": phase_voltage * complex(math.cos(sign * 4 * math.pi / 3),
                                     math.sin(sign * 4 * math.pi / 3)),
    }


def line_to_line_phasors(phase_voltages):
    """Calculate Vab, Vbc and Vca from phase-to-neutral voltage phasors."""
    if set(phase_voltages) != {"A", "B", "C"}:
        raise ValueError("Provide exactly phase A, B and C voltages.")
    a, b, c = (complex(phase_voltages[key]) for key in ("A", "B", "C"))
    values = (a.real, a.imag, b.real, b.imag, c.real, c.imag)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("Phase voltages must be finite.")
    return {"AB": a - b, "BC": b - c, "CA": c - a}


def neutral_current(phase_currents):
    """Return neutral conductor current phasor for currents directed source-to-load."""
    if set(phase_currents) != {"A", "B", "C"}:
        raise ValueError("Provide exactly phase A, B and C currents.")
    currents = [complex(phase_currents[key]) for key in ("A", "B", "C")]
    if not all(math.isfinite(value) for current in currents
               for value in (current.real, current.imag)):
        raise ValueError("Phase currents must be finite.")
    return -sum(currents)


def unbalanced_phase_power(phase_voltages, phase_currents):
    """Return phase-by-phase and total complex power for an unbalanced four-wire load."""
    result = phase_impedances_power(
        [phase_voltages[key] for key in ("A", "B", "C")],
        [phase_currents[key] for key in ("A", "B", "C")],
    )
    neutral = neutral_current(phase_currents)
    result["neutral_current"] = neutral
    result["neutral_current_magnitude_a"] = abs(neutral)
    result["neutral_current_angle_deg"] = math.degrees(math.atan2(neutral.imag, neutral.real))
    return result
