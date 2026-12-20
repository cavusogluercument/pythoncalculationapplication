"""Serializable schematic model and circuit netlist compiler for Circuit Designer."""

import json
from dataclasses import asdict, dataclass

from .ac_circuit_solver import solve_ac
from .circuit_solver import solve_dc


@dataclass
class Component:
    kind: str
    node_a: str
    node_b: str
    value: float
    x: int
    y: int


class CircuitDesign:
    """Grid-based two-terminal schematic model. Node IDs define electrical nets."""

    ALLOWED = frozenset({"resistor", "capacitor", "inductor", "current_source", "voltage_source"})

    def __init__(self):
        self.components = []
        self.ground_node = None
        self.node_positions = {}

    def add_component(self, kind, node_a, node_b, value, x=0, y=0):
        if kind not in self.ALLOWED:
            raise ValueError(f"Unsupported DC component: {kind}")
        if not node_a or not node_b or node_a == node_b:
            raise ValueError("A component must connect two distinct named nodes.")
        component = Component(kind, str(node_a), str(node_b), float(value), int(x), int(y))
        if kind in {"resistor", "capacitor", "inductor"} and component.value <= 0:
            raise ValueError(f"{kind.capitalize()} value must be positive.")
        self.components.append(component)
        return component

    def set_node_position(self, node, x, y):
        self.node_positions[str(node)] = [int(x), int(y)]

    def set_ground(self, node):
        if not node:
            raise ValueError("Ground node name cannot be empty.")
        self.ground_node = str(node)

    def remove_component(self, index):
        del self.components[index]

    def to_dict(self):
        return {"schema_version": 1, "ground_node": self.ground_node,
                "components": [asdict(component) for component in self.components],
                "node_positions": self.node_positions}

    @classmethod
    def from_dict(cls, payload):
        if payload.get("schema_version") != 1:
            raise ValueError("Unsupported circuit document version.")
        design = cls()
        for item in payload.get("components", []):
            design.add_component(**item)
        if payload.get("ground_node") is not None:
            design.set_ground(payload["ground_node"])
        design.node_positions = {str(node): [int(point[0]), int(point[1])]
                                 for node, point in payload.get("node_positions", {}).items()}
        return design

    def save(self, path):
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(self.to_dict(), handle, indent=2)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as handle:
            return cls.from_dict(json.load(handle))

    def solve_dc(self):
        nodes = sorted({node for item in self.components for node in (item.node_a, item.node_b)})
        if not nodes:
            raise ValueError("Place at least one component before solving.")
        ground = self.ground_node or "0"
        if ground not in nodes:
            raise ValueError(f"Ground node '{ground}' is not connected to a component.")
        resistors, current_sources, voltage_sources = [], [], []
        for item in self.components:
            if item.kind in {"capacitor", "inductor"}:
                raise ValueError("DC operating-point analysis does not support capacitors or inductors. Use AC analysis or transient analysis when available.")
            row = (item.node_a, item.node_b, item.value)
            if item.kind == "resistor":
                resistors.append(row)
            elif item.kind == "current_source":
                current_sources.append(row)
            else:
                voltage_sources.append(row)
        return solve_dc(nodes, resistors, current_sources, voltage_sources, ground=ground)

    def solve_ac(self, frequency_hz):
        nodes = sorted({node for item in self.components for node in (item.node_a, item.node_b)})
        if not nodes:
            raise ValueError("Place at least one component before solving.")
        ground = self.ground_node or "0"
        if ground not in nodes:
            raise ValueError(f"Ground node '{ground}' is not connected to a component.")
        groups = {kind: [] for kind in self.ALLOWED}
        for item in self.components:
            groups[item.kind].append((item.node_a, item.node_b, item.value))
        return solve_ac(nodes, frequency_hz, resistors=groups["resistor"],
                        inductors=groups["inductor"], capacitors=groups["capacitor"],
                        current_sources=groups["current_source"],
                        voltage_sources=groups["voltage_source"], ground=ground)

    def netlist(self):
        lines = ["* Python Calculation Suite DC netlist"]
        for index, item in enumerate(self.components, 1):
            prefix = {"resistor": "R", "capacitor": "C", "inductor": "L", "current_source": "I", "voltage_source": "V"}[item.kind]
            lines.append(f"{prefix}{index} {item.node_a} {item.node_b} {item.value:g}")
        if self.ground_node:
            lines.append(f".ground {self.ground_node}")
        lines.append(".end")
        return "\n".join(lines) + "\n"
