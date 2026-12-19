import numpy as np
import pytest

from calc_suite.control import (
    analyze,
    impulse_response,
    nyquist,
    pid_closed_loop,
    root_locus,
    step_metrics,
    step_response,
)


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


def test_step_response():
    time, response = step_response([1], [1, 1], 5, 50)
    np.testing.assert_allclose(response, 1 - np.exp(-time), atol=1e-9)


def test_impulse():
    time, response = impulse_response([1], [1, 1], 5, 50)
    np.testing.assert_allclose(response, np.exp(-time), atol=1e-9)


def test_nyquist():
    response = nyquist([1], [1, 1], 1/(2*np.pi), 10, 10)
    assert response[0] == pytest.approx(0.5-0.5j)


def test_metrics():
    time, response = step_response([1], [1, 1], 10, 1001)
    metrics = step_metrics(time, response, 1)
    assert metrics["settling_time"] == pytest.approx(3.92, abs=0.02)


def test_proportional_feedback():
    num, den = pid_closed_loop([1], [1, 1], 2, 0, 0)
    np.testing.assert_allclose(num, [2])
    np.testing.assert_allclose(den, [1, 3])


def test_root_locus():
    roots = root_locus([1], [1, 1], [0, 2])
    np.testing.assert_allclose(roots, [[-1], [-3]])
