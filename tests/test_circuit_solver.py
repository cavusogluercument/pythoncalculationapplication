import pytest

from calc_suite.circuit_solver import solve_dc


def test_resistive_divider():
    result = solve_dc(["0", "in", "out"], [("in", "out", 1000), ("out", "0", 1000)],
                      voltage_sources=[("in", "0", 12)])
    assert result["node_voltages"]["in"] == pytest.approx(12)
    assert result["node_voltages"]["out"] == pytest.approx(6)
    assert result["resistor_currents"][0][2] == pytest.approx(0.006)


def test_current_source_into_resistor():
    result = solve_dc(["0", "n1"], [("n1", "0", 2000)],
                      current_sources=[("0", "n1", 0.003)])
    assert result["node_voltages"]["n1"] == pytest.approx(6)


def test_series_voltage_sources():
    result = solve_dc(["0", "n1", "n2"], [],
                      voltage_sources=[("n1", "0", 5), ("n2", "n1", 3)],
                      resistors=[("n2", "0", 1000)])
    assert result["node_voltages"]["n1"] == pytest.approx(5)
    assert result["node_voltages"]["n2"] == pytest.approx(8)


def test_floating_network_rejected():
    with pytest.raises(ValueError, match="unique operating point"):
        solve_dc(["0", "a", "b"], [("a", "b", 1000)])


def test_nonpositive_resistance_rejected():
    with pytest.raises(ValueError, match="positive"):
        solve_dc(["0", "a"], [("a", "0", 0)])
