import json

import pytest

from calc_suite.circuit_design import CircuitDesign


def sample_design():
    design = CircuitDesign()
    design.add_component("voltage_source", "VIN", "0", 12, 120, 120)
    design.add_component("resistor", "VIN", "VOUT", 1000, 240, 120)
    design.add_component("resistor", "VOUT", "0", 1000, 360, 240)
    design.set_node_position("VIN", 120, 120)
    design.set_node_position("VOUT", 240, 120)
    design.set_node_position("0", 360, 240)
    design.set_ground("0")
    return design


def test_schematic_compiles_and_solves_voltage_divider():
    result = sample_design().solve_dc()
    assert result["node_voltages"]["VIN"] == pytest.approx(12)
    assert result["node_voltages"]["VOUT"] == pytest.approx(6)


def test_json_round_trip(tmp_path):
    original = sample_design()
    path = tmp_path / "divider.pcschematic"
    original.save(path)
    restored = CircuitDesign.load(path)
    assert restored.to_dict() == original.to_dict()
    assert restored.node_positions["VIN"] == [120, 120]
    assert restored.solve_dc()["node_voltages"]["VOUT"] == pytest.approx(6)


def test_netlist_export():
    netlist = sample_design().netlist()
    assert "V1 VIN 0 12" in netlist
    assert "R2 VIN VOUT 1000" in netlist
    assert ".ground 0" in netlist


def test_reject_invalid_component():
    design = CircuitDesign()
    with pytest.raises(ValueError):
        design.add_component("resistor", "a", "b", 0)


def test_ground_must_be_connected():
    design = CircuitDesign()
    design.add_component("resistor", "a", "b", 100)
    design.set_ground("0")
    with pytest.raises(ValueError, match="not connected"):
        design.solve_dc()


def test_schema_version_validation():
    with pytest.raises(ValueError):
        CircuitDesign.from_dict({"schema_version": 99, "components": []})
