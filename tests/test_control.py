import numpy as np
import pytest

from calc_suite.control import analyze


def test_low_pass():
    result = analyze([1], [1, 1], 1/(2*np.pi), 10, 10)
    assert result["magnitude_db"][0] == pytest.approx(-3.0103, abs=0.0001)
    assert result["phase_deg"][0] == pytest.approx(-45)
    assert result["stable"]


def test_unstable():
    assert not analyze([1], [1, -1])["stable"]


def test_invalid_denominator():
    with pytest.raises(ValueError):
        analyze([1], [0, 1])
