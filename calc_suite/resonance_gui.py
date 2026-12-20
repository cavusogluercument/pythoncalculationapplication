"""Interactive RLC resonance and impedance frequency-response workspace."""

import tkinter as tk
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from .resonance import parallel_resonance, series_frequency_response, series_resonance
from .ui_theme import create_window


def open_studio(parent=None):
    window = create_window(parent)
    window.title("RLC Resonance Analyzer")
    window.geometry("1000x760")
    root = ttk.Frame(window, padding=14)
    root.pack(fill="both", expand=True)
    ttk.Label(root, text="RLC RESONANCE ANALYZER", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(root, text="Ideal lumped components · Series RLC response · SI units").pack(anchor="w", pady=(2, 12))

    controls = ttk.Frame(root)
    controls.pack(fill="x")
    variables = {
        "R (Ω)": tk.StringVar(value="10"),
        "L (H)": tk.StringVar(value="0.1"),
        "C (F)": tk.StringVar(value="0.0001"),
        "Start (Hz)": tk.StringVar(value="10"),
        "Stop (Hz)": tk.StringVar(value="1000"),
    }
    for index, (label, variable) in enumerate(variables.items()):
        cell = ttk.Frame(controls, padding=4)
        cell.grid(row=0, column=index, sticky="ew")
        controls.columnconfigure(index, weight=1)
        ttk.Label(cell, text=label).pack(anchor="w")
        ttk.Entry(cell, textvariable=variable, width=14).pack(fill="x")

    summary = tk.StringVar(value="Enter component values and select Analyze.")
    ttk.Label(root, textvariable=summary, wraplength=920).pack(anchor="w", pady=10)
    figure = Figure(figsize=(8, 4.8), dpi=100)
    magnitude_axis = figure.add_subplot(211)
    phase_axis = figure.add_subplot(212, sharex=magnitude_axis)
    figure.tight_layout(pad=2.0)
    canvas = FigureCanvasTkAgg(figure, master=root)
    canvas.get_tk_widget().pack(fill="both", expand=True)

    def analyze():
        try:
            resistance, inductance, capacitance, start, stop = (
                float(variables[key].get()) for key in variables
            )
            result = series_resonance(resistance, inductance, capacitance)
            frequency, magnitude, phase = series_frequency_response(
                resistance, inductance, capacitance, start, stop
            )
            parallel = parallel_resonance(inductance, capacitance, resistance)
            summary.set(
                f"Series resonance: {result['resonant_frequency_hz']:.6g} Hz  |  "
                f"Q: {result['quality_factor']:.6g}  |  "
                f"Bandwidth (approx. high-Q): {result['bandwidth_hz']:.6g} Hz  |  "
                f"Ideal parallel LC resonance: {parallel['resonant_frequency_hz']:.6g} Hz"
            )
            magnitude_axis.clear()
            phase_axis.clear()
            magnitude_axis.semilogx(frequency, magnitude)
            magnitude_axis.set_ylabel("|Z| (Ω)")
            magnitude_axis.grid(True, which="both", alpha=0.25)
            phase_axis.semilogx(frequency, phase)
            phase_axis.set_ylabel("Phase (°)")
            phase_axis.set_xlabel("Frequency (Hz)")
            phase_axis.grid(True, which="both", alpha=0.25)
            for axis in (magnitude_axis, phase_axis):
                axis.axvline(result["resonant_frequency_hz"], linestyle="--", alpha=0.65)
            canvas.draw_idle()
        except (ValueError, OverflowError) as error:
            messagebox.showerror("Invalid RLC input", str(error))

    ttk.Button(root, text="Analyze frequency response", command=analyze).pack(fill="x", pady=(8, 0), before=canvas.get_tk_widget())
    analyze()
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_studio()
