"""Power Quality Analyzer desktop workspace for sampled waveform CSV files."""

import csv
from .ui_theme import create_window
import tkinter as tk
from .project_integration import save_snapshot_dialog
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

from .power_quality import analyze_power_quality, voltage_events


def _load_column(path, column):
    values = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or column not in reader.fieldnames:
            raise ValueError(f"CSV must contain a '{column}' column.")
        for row in reader:
            value = row.get(column)
            if value is None or not value.strip():
                raise ValueError(f"Missing {column!r} sample on CSV row {reader.line_num}.")
            sample = float(value)
            if not np.isfinite(sample):
                raise ValueError(f"Nonfinite {column!r} sample on CSV row {reader.line_num}.")
            values.append(sample)
    return np.asarray(values, dtype=float)


def open_studio(parent=None):
    window = create_window(parent)
    window.title("Power Quality Analyzer — FFT & THD")
    window.geometry("1080x780")
    root = ttk.Frame(window, padding=14)
    root.pack(fill="both", expand=True)
    ttk.Label(root, text="POWER QUALITY ANALYZER", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(root, text="CSV sampled waveforms · FFT · Harmonics · THD · RMS and real power").pack(anchor="w", pady=(2, 10))

    variables = {
        "Voltage CSV": tk.StringVar(),
        "Current CSV": tk.StringVar(),
        "Voltage column": tk.StringVar(value="voltage"),
        "Current column": tk.StringVar(value="current"),
        "Sample rate (Hz)": tk.StringVar(value="5000"),
        "Fundamental (Hz)": tk.StringVar(value="50"),
        "Max harmonic": tk.StringVar(value="25"),
        "Nominal voltage (V RMS)": tk.StringVar(value="230"),
    }
    fields = ttk.Frame(root)
    fields.pack(fill="x")
    for index, (label, variable) in enumerate(variables.items()):
        row, col = divmod(index, 2)
        cell = ttk.Frame(fields, padding=4)
        cell.grid(row=row, column=col, sticky="ew")
        fields.columnconfigure(col, weight=1)
        ttk.Label(cell, text=label).pack(anchor="w")
        ttk.Entry(cell, textvariable=variable).pack(fill="x")

    def browse(key):
        selected = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if selected:
            variables[key].set(selected)

    for col, key in enumerate(("Voltage CSV", "Current CSV")):
        ttk.Button(fields, text=f"Browse {key}", command=lambda item=key: browse(item)).grid(
            row=4, column=col, padx=5, pady=3, sticky="ew")

    summary = tk.StringVar(value="Load voltage and current CSV files to begin.")
    ttk.Label(root, textvariable=summary, wraplength=1000).pack(anchor="w", pady=8)
    figure = Figure(figsize=(9, 5), dpi=100)
    voltage_axis = figure.add_subplot(211)
    current_axis = figure.add_subplot(212)
    canvas = FigureCanvasTkAgg(figure, master=root)
    canvas.get_tk_widget().pack(fill="both", expand=True)
    output = tk.Text(root, height=8, bg="#1c293b", fg="#e5edf8", wrap="word")
    last_snapshot = {}
    output.pack(fill="x", pady=8)

    def analyze():
        last_snapshot.clear()
        try:
            voltage = _load_column(variables["Voltage CSV"].get(), variables["Voltage column"].get())
            current = _load_column(variables["Current CSV"].get(), variables["Current column"].get())
            result = analyze_power_quality(
                voltage, current, float(variables["Sample rate (Hz)"].get()),
                float(variables["Fundamental (Hz)"].get()), int(variables["Max harmonic"].get()))
            events = voltage_events(voltage, float(variables["Sample rate (Hz)"].get()),
                                    float(variables["Fundamental (Hz)"].get()),
                                    float(variables["Nominal voltage (V RMS)"].get()))
            result["voltage_events"] = events
            last_snapshot["parameters"] = {key: variable.get() for key, variable in variables.items()}
            last_snapshot["results"] = {key: value for key, value in result.items() if key not in ("voltage_spectrum", "current_spectrum")}
            last_snapshot["results"]["voltage_spectrum"] = [v.tolist() for v in result["voltage_spectrum"]]
            last_snapshot["results"]["current_spectrum"] = [v.tolist() for v in result["current_spectrum"]]
            v_freq, v_amp = result["voltage_spectrum"]
            i_freq, i_amp = result["current_spectrum"]
            voltage_axis.clear()
            current_axis.clear()
            voltage_axis.stem(v_freq, v_amp, markerfmt=" ", basefmt=" ")
            voltage_axis.set_xlim(0, min(float(variables["Sample rate (Hz)"].get()) / 2, 1500))
            voltage_axis.set_ylabel("Voltage peak (V)")
            voltage_axis.set_title("Voltage harmonic spectrum")
            voltage_axis.grid(True, alpha=0.25)
            current_axis.stem(i_freq, i_amp, markerfmt=" ", basefmt=" ")
            current_axis.set_xlim(0, min(float(variables["Sample rate (Hz)"].get()) / 2, 1500))
            current_axis.set_ylabel("Current peak (A)")
            current_axis.set_xlabel("Frequency (Hz)")
            current_axis.set_title("Current harmonic spectrum")
            current_axis.grid(True, alpha=0.25)
            figure.tight_layout()
            canvas.draw_idle()
            summary.set(f"Voltage THD: {result['voltage_thd_percent']:.3f}%  |  Current THD: {result['current_thd_percent']:.3f}%")
            output.delete("1.0", "end")
            output.insert("end", f"Voltage RMS: {result['voltage_rms']:.6g} V\n")
            output.insert("end", f"Current RMS: {result['current_rms']:.6g} A\n")
            output.insert("end", f"Active power: {result['active_power_w']:.6g} W\n")
            output.insert("end", f"Apparent power: {result['apparent_power_va']:.6g} VA\n")
            output.insert("end", f"True power factor: {result['power_factor']:.6g}\n")
            output.insert("end", f"\nVoltage events: {len(events['events'])}\n")
            for event in events["events"]:
                output.insert("end", f"{event['kind']}: {event['start_s']:.3f}–{event['end_s']:.3f} s; {event['min_rms']:.3g}–{event['max_rms']:.3g} V RMS\n")
            output.insert("end", "\nTHD estimates depend on sampling, windowing and record length. Use synchronized, uniformly sampled voltage/current records and validate instrument settings.")
        except (ValueError, OSError, KeyError, csv.Error) as error:
            summary.set("Analysis failed. Check synchronized CSV samples and settings.")
            output.delete("1.0", "end")
            messagebox.showerror("Power quality input error", str(error), parent=window)

    def save_to_project():
        if not last_snapshot:
            messagebox.showinfo("Save to project", "Analyze waveforms first.", parent=window)
            return
        saved = save_snapshot_dialog(window, title="Power quality harmonic analysis",
            module="Power Quality Studio", parameters=last_snapshot["parameters"],
            results=last_snapshot["results"])
        if saved:
            messagebox.showinfo("Project archive", "Saved calculation #" + str(saved), parent=window)

    ttk.Button(root, text="Analyze waveforms", command=analyze).pack(fill="x")
    ttk.Button(root, text="Save to project", command=save_to_project).pack(fill="x", pady=4)
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_studio()
