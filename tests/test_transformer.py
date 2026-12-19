import pytest

from calc_suite.transformer import (
    approximate_voltage_regulation,
    copper_loss,
    efficiency,
    ideal_secondary_voltage,
    referred_impedance,
    turns_ratio,
    voltage_regulation_percent,
)


def test_ideal_turns_ratio_and_voltage():
    assert turns_ratio(1000, 100) == 10
    assert ideal_secondary_voltage(2300, 1000, 100) == 230


def test_voltage_regulation_lagging_leading():
    lagging = approximate_voltage_regulation(0.5, 1.0, 10, 0.8, "lagging")
    leading = approximate_voltage_regulation(0.5, 1.0, 10, 0.8, "leading")
    assert lagging > leading
    assert voltage_regulation_percent(0.5, 1.0, 10, 230, 0.8) == pytest.approx(100 * lagging / 230)


def test_losses_and_efficiency():
    assert copper_loss(10, 0.2) == pytest.approx(20)
    result = efficiency(1000, 30, 20)
    assert result["total_losses_w"] == 50
    assert result["efficiency_percent"] == pytest.approx(100 * 1000 / 1050)


def test_refer_impedance_to_primary():
    assert referred_impedance(2 + 3j, 10) == 200 + 300j


def test_invalid_values_rejected():
    with pytest.raises(ValueError):
        turns_ratio(0, 100)
    with pytest.raises(ValueError):
        approximate_voltage_regulation(0.5, 1, 10, 1.2, "lagging")
