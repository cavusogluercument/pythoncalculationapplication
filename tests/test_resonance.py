import math

import numpy as np
import pytest

from calc_suite.resonance import (
    parallel_resonance,
    series_frequency_response,
    series_impedance,
    series_resonance,
)


def test_series_resonance_and_quality_factor():
    result = series_resonance(10, 0.1, 100e-6)
    assert result["resonant_frequency_hz"] == pytest.approx(1 / (2 * math.pi * math.sqrt(0.1 * 100e-6)))
    assert result["quality_factor"] == pytest.approx(math.sqrt(0.1 / 100e-6) / 10)
    assert result["bandwidth_hz"] == pytest.approx(10 / (2 * math.pi * 0.1))


def test_series_impedance_is_resistive_at_resonance():
    result = series_resonance(10, 0.1, 100e-6)
    z = series_impedance(10, 0.1, 100e-6, result["resonant_frequency_hz"])
    assert z == pytest.approx(10 + 0j)


def test_frequency_response_contains_resonance():
    result = series_resonance(10, 0.1, 100e-6)
    frequencies, magnitude, phase = series_frequency_response(
        10, 0.1, 100e-6, result["resonant_frequency_hz"] / 10,
        result["resonant_frequency_hz"] * 10, 1001)
    index = int(np.argmin(magnitude))
    assert frequencies[index] == pytest.approx(result["resonant_frequency_hz"], rel=0.01)
    assert magnitude[index] == pytest.approx(10, rel=0.01)
    assert phase[index] == pytest.approx(0, abs=1)


def test_parallel_resonance_and_high_q_approximation():
    result = parallel_resonance(0.1, 100e-6, 2)
    assert result["resonant_frequency_hz"] == pytest.approx(1 / (2 * math.pi * math.sqrt(1e-5)))
    assert result["quality_factor_approx"] > 0
    assert result["parallel_resistance_approx_ohm"] > 0


def test_invalid_frequency_range_rejected():
    with pytest.raises(ValueError):
        series_frequency_response(10, 0.1, 100e-6, 100, 10)
