import numpy as np
import pytest

from calc_suite.power_quality import analyze_power_quality, harmonic_analysis, spectrum


def sampled_signal(sample_rate=5000, duration=1.0):
    time = np.arange(int(sample_rate * duration)) / sample_rate
    voltage = 230 * np.sqrt(2) * np.sin(2 * np.pi * 50 * time)
    voltage += 23 * np.sqrt(2) * np.sin(2 * np.pi * 150 * time)
    current = 10 * np.sqrt(2) * np.sin(2 * np.pi * 50 * time - 0.2)
    return time, voltage, current


def test_spectrum_finds_peak_frequency():
    _, voltage, _ = sampled_signal()
    frequencies, amplitudes = spectrum(voltage, 5000)
    assert frequencies[np.argmax(amplitudes)] == pytest.approx(50)
    assert amplitudes.max() == pytest.approx(230 * np.sqrt(2), rel=0.01)


def test_voltage_thd_with_third_harmonic():
    _, voltage, _ = sampled_signal()
    result = harmonic_analysis(voltage, 5000, 50, 9)
    assert result["fundamental_rms"] == pytest.approx(230, rel=0.01)
    assert result["thd_percent"] == pytest.approx(10, rel=0.02)


def test_waveform_power_quality_metrics():
    _, voltage, current = sampled_signal()
    result = analyze_power_quality(voltage, current, 5000, 50, 9)
    assert result["voltage_rms"] > 230
    assert result["current_rms"] == pytest.approx(10, rel=0.01)
    assert result["active_power_w"] > 0
    assert 0 < result["power_factor"] <= 1


def test_invalid_sample_counts_rejected():
    with pytest.raises(ValueError):
        spectrum([1, 2, 3], 1000)


def test_voltage_current_sample_lengths_must_match():
    _, voltage, current = sampled_signal()
    with pytest.raises(ValueError):
        analyze_power_quality(voltage, current[:-1], 5000, 50)


def test_voltage_events_detect_sag_swell_and_interruption():
    from calc_suite.power_quality import voltage_events

    cycle = np.sqrt(2)*np.sin(2*np.pi*np.arange(100)/100)
    signal = np.concatenate([230*cycle, 115*cycle, 115*cycle,
                             300*cycle, np.zeros(100), 230*cycle])
    result = voltage_events(signal, 5000, 50, 230)
    assert [event["kind"] for event in result["events"]] == [
        "sag", "swell", "interruption"]
    assert result["events"][0]["duration_s"] == pytest.approx(0.04)


def test_nominal_voltage_has_no_events():
    from calc_suite.power_quality import voltage_events

    time = np.arange(5000)/5000
    signal = 230*np.sqrt(2)*np.sin(2*np.pi*50*time)
    assert voltage_events(signal, 5000, 50, 230)["events"] == []
