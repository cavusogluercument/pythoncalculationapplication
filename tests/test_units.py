import pytest

from calc_suite.units import convert


@pytest.mark.parametrize(("value", "group", "source", "target", "expected"), [
    (1, "Length", "in", "cm", 2.54),
    (1, "Energy", "kWh", "J", 3600000),
    (32, "Temperature", "°F", "°C", 0),
    (0, "Temperature", "°C", "K", 273.15),
])
def test_conversion(value, group, source, target, expected):
    assert convert(value, group, source, target) == pytest.approx(expected)


def test_absolute_zero():
    with pytest.raises(ValueError):
        convert(-1, "Temperature", "K", "°C")
