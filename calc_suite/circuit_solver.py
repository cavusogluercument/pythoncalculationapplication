"""DC circuit solver using modified nodal analysis (MNA).

All values use SI units. Resistors are (node_a, node_b, resistance_ohm),
current sources are (node_a, node_b, current_ampere) with current flowing
from a to b, and voltage sources are (node_a, node_b, voltage_volt)
with V(a)-V(b)=voltage.
"""

import math

import numpy as np


def solve_dc(nodes, resistors, current_sources=(), voltage_sources=(), ground="0"):
    nodes = list(dict.fromkeys(nodes))
    if ground not in nodes:
        raise ValueError("Ground node must be included in nodes.")
    unknown_nodes = [node for node in nodes if node != ground]
    if not unknown_nodes:
        raise ValueError("At least one non-ground node is required.")
    if len(unknown_nodes) > 50 or len(voltage_sources) > 20:
        raise ValueError("Circuit exceeds supported size (50 nodes, 20 voltage sources).")
    index = {node: i for i, node in enumerate(unknown_nodes)}
    n, m = len(unknown_nodes), len(voltage_sources)
    matrix = np.zeros((n + m, n + m), dtype=float)
    rhs = np.zeros(n + m, dtype=float)

    def node_index(node):
        if node == ground:
            return None
        if node not in index:
            raise ValueError(f"Unknown circuit node: {node}")
        return index[node]

    for a, b, resistance in resistors:
        if not math.isfinite(resistance) or resistance <= 0:
            raise ValueError("Resistance must be finite and positive.")
        ia, ib = node_index(a), node_index(b)
        conductance = 1.0 / resistance
        if ia is not None:
            matrix[ia, ia] += conductance
        if ib is not None:
            matrix[ib, ib] += conductance
        if ia is not None and ib is not None:
            matrix[ia, ib] -= conductance
            matrix[ib, ia] -= conductance

    for a, b, current in current_sources:
        if not math.isfinite(current):
            raise ValueError("Current source values must be finite.")
        ia, ib = node_index(a), node_index(b)
        if ia is not None:
            rhs[ia] -= current
        if ib is not None:
            rhs[ib] += current

    for source_number, (a, b, voltage) in enumerate(voltage_sources):
        if not math.isfinite(voltage):
            raise ValueError("Voltage source values must be finite.")
        ia, ib = node_index(a), node_index(b)
        source_row = n + source_number
        if ia is not None:
            matrix[ia, source_row] += 1
            matrix[source_row, ia] += 1
        if ib is not None:
            matrix[ib, source_row] -= 1
            matrix[source_row, ib] -= 1
        rhs[source_row] = voltage

    try:
        solution = np.linalg.solve(matrix, rhs)
    except np.linalg.LinAlgError as error:
        raise ValueError("Circuit has no unique operating point; check floating nodes or source constraints.") from error

    if not np.isfinite(solution).all():
        raise ValueError("Circuit solution is not finite.")
    voltages = {ground: 0.0, **{node: float(solution[i]) for node, i in index.items()}}
    source_currents = [float(solution[n + i]) for i in range(m)]
    resistor_currents = [
        (a, b, float((voltages[a] - voltages[b]) / resistance))
        for a, b, resistance in resistors
    ]
    return {"node_voltages": voltages, "voltage_source_currents": source_currents,
            "resistor_currents": resistor_currents, "mna_matrix": matrix, "rhs": rhs}
