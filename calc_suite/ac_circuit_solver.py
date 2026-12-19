"""Single-frequency sinusoidal steady-state AC circuit analysis (phasors).

All inputs use SI units. Phasors are RMS values. Passive sign convention:
impedances are connected between node_a and node_b. Source tuples follow
the DC circuit solver orientation.
"""

import math

import numpy as np


def solve_ac(nodes, frequency, resistors=(), inductors=(), capacitors=(),
             current_sources=(), voltage_sources=(), ground="0"):
    if not math.isfinite(frequency) or frequency <= 0:
        raise ValueError("Frequency must be finite and positive.")
    nodes = list(dict.fromkeys(nodes))
    if ground not in nodes:
        raise ValueError("Ground node must be included in nodes.")
    unknown = [node for node in nodes if node != ground]
    if not unknown or len(unknown) > 50 or len(voltage_sources) > 20:
        raise ValueError("Circuit size is invalid or exceeds supported limits.")
    index = {node: i for i, node in enumerate(unknown)}
    n, m = len(unknown), len(voltage_sources)
    matrix = np.zeros((n + m, n + m), dtype=complex)
    rhs = np.zeros(n + m, dtype=complex)
    omega = 2 * math.pi * frequency

    def node_index(node):
        if node == ground:
            return None
        if node not in index:
            raise ValueError(f"Unknown circuit node: {node}")
        return index[node]

    def stamp_admittance(a, b, admittance):
        ia, ib = node_index(a), node_index(b)
        if ia is not None:
            matrix[ia, ia] += admittance
        if ib is not None:
            matrix[ib, ib] += admittance
        if ia is not None and ib is not None:
            matrix[ia, ib] -= admittance
            matrix[ib, ia] -= admittance

    for a, b, resistance in resistors:
        if not math.isfinite(resistance) or resistance <= 0:
            raise ValueError("Resistance must be finite and positive.")
        stamp_admittance(a, b, 1 / resistance)
    for a, b, inductance in inductors:
        if not math.isfinite(inductance) or inductance <= 0:
            raise ValueError("Inductance must be finite and positive.")
        stamp_admittance(a, b, 1 / (1j * omega * inductance))
    for a, b, capacitance in capacitors:
        if not math.isfinite(capacitance) or capacitance <= 0:
            raise ValueError("Capacitance must be finite and positive.")
        stamp_admittance(a, b, 1j * omega * capacitance)

    for a, b, current in current_sources:
        value = complex(current)
        if not math.isfinite(value.real) or not math.isfinite(value.imag):
            raise ValueError("Current phasors must be finite.")
        ia, ib = node_index(a), node_index(b)
        if ia is not None:
            rhs[ia] -= value
        if ib is not None:
            rhs[ib] += value

    for k, (a, b, voltage) in enumerate(voltage_sources):
        value = complex(voltage)
        if not math.isfinite(value.real) or not math.isfinite(value.imag):
            raise ValueError("Voltage phasors must be finite.")
        ia, ib = node_index(a), node_index(b)
        row = n + k
        if ia is not None:
            matrix[ia, row] += 1
            matrix[row, ia] += 1
        if ib is not None:
            matrix[ib, row] -= 1
            matrix[row, ib] -= 1
        rhs[row] = value

    try:
        solution = np.linalg.solve(matrix, rhs)
    except np.linalg.LinAlgError as error:
        raise ValueError("AC circuit has no unique solution; check floating nodes and ideal-source constraints.") from error
    if not np.isfinite(solution.real).all() or not np.isfinite(solution.imag).all():
        raise ValueError("AC solution is not finite.")
    voltages = {ground: 0j, **{node: complex(solution[i]) for node, i in index.items()}}
    return {
        "frequency_hz": frequency,
        "node_voltages_rms": voltages,
        "voltage_source_currents_rms": [complex(solution[n + k]) for k in range(m)],
        "mna_matrix": matrix,
        "rhs": rhs,
    }


def polar(value):
    """Return (RMS magnitude, phase degrees) for a complex phasor."""
    value = complex(value)
    return abs(value), math.degrees(math.atan2(value.imag, value.real))
