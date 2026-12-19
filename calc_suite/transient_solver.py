"""Time-domain transient response of ideal series RC, RL and RLC circuits.

The solver uses state-space ODE integration (SciPy solve_ivp). It models a
series circuit driven by a DC step at t=0. Capacitor voltage and inductor
current initial conditions are explicitly configurable.
"""

import math

import numpy as np
from scipy.integrate import solve_ivp


def simulate_series_transient(resistance, voltage_step, stop_time, *,
                              capacitance=None, inductance=None,
                              initial_capacitor_voltage=0.0,
                              initial_inductor_current=0.0,
                              samples=1000, source_type="step", frequency_hz=50,
                              source_amplitude=None, source_offset=0.0, duty_cycle=0.5):
    """Simulate a series RC/RL/RLC circuit after a DC voltage step.

    Provide C for RC/RLC and/or L for RL/RLC. Returns time, source,
    capacitor voltage, inductor/current waveforms and resistor voltage.
    """
    for name, value in (("Resistance", resistance), ("Stop time", stop_time)):
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive.")
    if not math.isfinite(voltage_step):
        raise ValueError("Step voltage must be finite.")
    if capacitance is None and inductance is None:
        raise ValueError("Provide capacitance, inductance, or both.")
    if capacitance is not None and (not math.isfinite(capacitance) or capacitance <= 0):
        raise ValueError("Capacitance must be finite and positive.")
    if inductance is not None and (not math.isfinite(inductance) or inductance <= 0):
        raise ValueError("Inductance must be finite and positive.")
    if not math.isfinite(initial_capacitor_voltage) or not math.isfinite(initial_inductor_current):
        raise ValueError("Initial conditions must be finite.")
    if not isinstance(samples, int) or not 50 <= samples <= 200000:
        raise ValueError("Samples must be an integer from 50 to 200000.")

    if source_type not in {"step", "sine", "square"}:
        raise ValueError("Source type must be step, sine or square.")
    if not math.isfinite(frequency_hz) or frequency_hz <= 0:
        raise ValueError("Source frequency must be finite and positive.")
    if not math.isfinite(source_offset):
        raise ValueError("Source offset must be finite.")
    if not 0 < duty_cycle < 1:
        raise ValueError("Square-wave duty cycle must be between 0 and 1.")
    amplitude = voltage_step if source_amplitude is None else source_amplitude
    if not math.isfinite(amplitude):
        raise ValueError("Source amplitude must be finite.")
    time = np.linspace(0.0, stop_time, samples)
    def source_at(t):
        if source_type == "step":
            return voltage_step
        if source_type == "sine":
            return source_offset + amplitude * math.sin(2 * math.pi * frequency_hz * t)
        phase = (t * frequency_hz) % 1.0
        return source_offset + (amplitude if phase < duty_cycle else -amplitude)
    source = np.asarray([source_at(t) for t in time])

    if capacitance is not None and inductance is not None:
        # States: [inductor current, capacitor voltage].
        def derivative(_time, state):
            current, capacitor_voltage = state
            di_dt = (source_at(_time) - resistance * current - capacitor_voltage) / inductance
            dv_dt = current / capacitance
            return (di_dt, dv_dt)

        initial = (initial_inductor_current, initial_capacitor_voltage)
        result = solve_ivp(derivative, (0.0, stop_time), initial, t_eval=time,
                           rtol=1e-8, atol=1e-10)
        if not result.success:
            raise ValueError(f"Transient integration failed: {result.message}")
        current, capacitor_voltage = result.y
        inductor_voltage = inductance * np.gradient(current, time)
    elif capacitance is not None:
        # Series RC: capacitor voltage is the state.
        def derivative(_time, state):
            return ((source_at(_time) - state[0]) / (resistance * capacitance),)

        result = solve_ivp(derivative, (0.0, stop_time),
                           (initial_capacitor_voltage,), t_eval=time,
                           rtol=1e-8, atol=1e-10)
        if not result.success:
            raise ValueError(f"Transient integration failed: {result.message}")
        capacitor_voltage = result.y[0]
        current = (source - capacitor_voltage) / resistance
        inductor_voltage = np.zeros_like(time)
    else:
        # Series RL: inductor current is the state.
        def derivative(_time, state):
            return ((source_at(_time) - resistance * state[0]) / inductance,)

        result = solve_ivp(derivative, (0.0, stop_time),
                           (initial_inductor_current,), t_eval=time,
                           rtol=1e-8, atol=1e-10)
        if not result.success:
            raise ValueError(f"Transient integration failed: {result.message}")
        current = result.y[0]
        capacitor_voltage = np.zeros_like(time)
        inductor_voltage = source - resistance * current

    resistor_voltage = resistance * current
    return {
        "time_s": time,
        "source_voltage_v": source,
        "current_a": current,
        "capacitor_voltage_v": capacitor_voltage,
        "inductor_voltage_v": inductor_voltage,
        "resistor_voltage_v": resistor_voltage,
        "source_type": source_type,
        "topology": "RLC" if capacitance is not None and inductance is not None
                    else ("RC" if capacitance is not None else "RL"),
    }
