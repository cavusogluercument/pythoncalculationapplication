"""Power-quality analysis for sampled voltage/current waveforms.

Samples must be uniformly spaced. THD is calculated from the fundamental
and integer harmonics using a Hann-windowed real FFT with coherent-gain
correction. For accurate amplitudes, choose an integer number of cycles.
"""

import math

import numpy as np


def _waveform(samples, sample_rate_hz, name):
    data = np.asarray(samples, dtype=float)
    if data.ndim != 1 or data.size < 16:
        raise ValueError(f"{name} must contain at least 16 one-dimensional samples.")
    if not np.isfinite(data).all():
        raise ValueError(f"{name} samples must be finite.")
    if not math.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("Sample rate must be finite and positive.")
    return data


def spectrum(samples, sample_rate_hz, window="hann"):
    """Return single-sided peak-amplitude spectrum and frequency bins."""
    data = _waveform(samples, sample_rate_hz, "Waveform")
    if window == "hann":
        weights = np.hanning(data.size)
    elif window == "rectangular":
        weights = np.ones(data.size)
    else:
        raise ValueError("Window must be 'hann' or 'rectangular'.")
    coherent_gain = float(np.mean(weights))
    if coherent_gain <= 0:
        raise ValueError("Window coherent gain must be positive.")
    centered = (data - np.mean(data)) * weights
    transform = np.fft.rfft(centered)
    amplitude = np.abs(transform) * (2.0 / (data.size * coherent_gain))
    amplitude[0] *= 0.5
    if data.size % 2 == 0:
        amplitude[-1] *= 0.5
    frequencies = np.fft.rfftfreq(data.size, d=1.0 / sample_rate_hz)
    return frequencies, amplitude


def harmonic_analysis(samples, sample_rate_hz, fundamental_hz, max_harmonic=25,
                      window="hann"):
    """Estimate harmonic RMS magnitudes and THD relative to specified fundamental."""
    if not math.isfinite(fundamental_hz) or fundamental_hz <= 0:
        raise ValueError("Fundamental frequency must be finite and positive.")
    if not isinstance(max_harmonic, int) or not 2 <= max_harmonic <= 100:
        raise ValueError("Maximum harmonic must be an integer from 2 to 100.")
    frequencies, amplitudes = spectrum(samples, sample_rate_hz, window)
    nyquist = sample_rate_hz / 2.0
    if fundamental_hz >= nyquist:
        raise ValueError("Fundamental must be below the Nyquist frequency.")
    bin_width = sample_rate_hz / (len(samples))
    harmonic_values = {}
    for order in range(1, max_harmonic + 1):
        target = order * fundamental_hz
        if target >= nyquist:
            break
        mask = np.abs(frequencies - target) <= max(bin_width * 1.5, target * 0.002)
        indices = np.flatnonzero(mask)
        if indices.size == 0:
            harmonic_values[order] = 0.0
        else:
            peak = float(np.max(amplitudes[indices]))
            harmonic_values[order] = peak / math.sqrt(2.0)
    fundamental_rms = harmonic_values.get(1, 0.0)
    if fundamental_rms <= np.finfo(float).eps:
        raise ValueError("Fundamental component could not be resolved.")
    harmonic_rms = math.sqrt(sum(value**2 for order, value in harmonic_values.items() if order >= 2))
    return {
        "fundamental_hz": fundamental_hz,
        "fundamental_rms": fundamental_rms,
        "harmonics_rms": harmonic_values,
        "thd_ratio": harmonic_rms / fundamental_rms,
        "thd_percent": 100.0 * harmonic_rms / fundamental_rms,
        "frequencies_hz": frequencies,
        "amplitudes_peak": amplitudes,
    }


def analyze_power_quality(voltage_samples, current_samples, sample_rate_hz,
                          fundamental_hz, max_harmonic=25):
    """Analyze voltage/current THD and sampled-waveform RMS and real power."""
    voltage = _waveform(voltage_samples, sample_rate_hz, "Voltage")
    current = _waveform(current_samples, sample_rate_hz, "Current")
    if voltage.size != current.size:
        raise ValueError("Voltage and current waveforms must have equal sample counts.")
    v_analysis = harmonic_analysis(voltage, sample_rate_hz, fundamental_hz, max_harmonic)
    i_analysis = harmonic_analysis(current, sample_rate_hz, fundamental_hz, max_harmonic)
    voltage_rms = float(np.sqrt(np.mean(voltage**2)))
    current_rms = float(np.sqrt(np.mean(current**2)))
    active_power = float(np.mean(voltage * current))
    apparent_power = voltage_rms * current_rms
    return {
        "voltage_rms": voltage_rms,
        "current_rms": current_rms,
        "active_power_w": active_power,
        "apparent_power_va": apparent_power,
        "power_factor": active_power / apparent_power if apparent_power else 1.0,
        "voltage_thd_percent": v_analysis["thd_percent"],
        "current_thd_percent": i_analysis["thd_percent"],
        "voltage_harmonics_rms": v_analysis["harmonics_rms"],
        "current_harmonics_rms": i_analysis["harmonics_rms"],
        "voltage_spectrum": (v_analysis["frequencies_hz"], v_analysis["amplitudes_peak"]),
        "current_spectrum": (i_analysis["frequencies_hz"], i_analysis["amplitudes_peak"]),
    }


def voltage_events(samples, sample_rate_hz, fundamental_hz, nominal_rms,
                   sag_ratio=0.9, swell_ratio=1.1, interruption_ratio=0.1):
    """Screen nonoverlapping one-cycle RMS blocks for voltage events.

    This is an educational screening method, not IEC compliance measurement.
    Event times are quantized to complete blocks; trailing samples are ignored.
    """
    data = _waveform(samples, sample_rate_hz, "Voltage")
    if not math.isfinite(fundamental_hz) or fundamental_hz <= 0:
        raise ValueError("Fundamental must be finite and positive.")
    if not math.isfinite(nominal_rms) or nominal_rms <= 0:
        raise ValueError("Nominal RMS must be finite and positive.")
    if not all(map(math.isfinite, (interruption_ratio, sag_ratio, swell_ratio))) or not 0 < interruption_ratio < sag_ratio < 1 < swell_ratio:
        raise ValueError("Invalid event thresholds.")
    size = round(sample_rate_hz / fundamental_hz)
    if size < 8 or len(data) < size:
        raise ValueError("At least one complete cycle with eight samples is required.")
    blocks = data[:len(data)//size*size].reshape(-1, size)
    rms = np.sqrt(np.mean(blocks**2, axis=1))
    events = []
    for index, value in enumerate(rms):
        ratio = value / nominal_rms
        kind = ("interruption" if ratio < interruption_ratio else
                "sag" if ratio < sag_ratio else "swell" if ratio > swell_ratio else None)
        if kind is None:
            continue
        start, end = index*size/sample_rate_hz, (index+1)*size/sample_rate_hz
        if events and events[-1]["kind"] == kind and events[-1]["end_s"] == start:
            event = events[-1]
            event["end_s"] = end
            event["min_rms"] = min(event["min_rms"], float(value))
            event["max_rms"] = max(event["max_rms"], float(value))
        else:
            events.append({"kind": kind, "start_s": start, "end_s": end,
                           "min_rms": float(value), "max_rms": float(value)})
    for event in events:
        event["duration_s"] = event["end_s"] - event["start_s"]
    return {"time_s": (np.arange(len(rms))*size/sample_rate_hz).tolist(),
            "rms_v": rms.tolist(), "events": events,
            "block_duration_s": size/sample_rate_hz}
