"""Three-phase balanced and unbalanced power analysis workspace."""

import cmath
import math
import tkinter as tk
from tkinter import messagebox, ttk

from .project_integration import save_snapshot_dialog
from .three_phase import (
    compensation_capacitance,
    delta_phase_values,
    line_to_line_phasors,
    phase_sequence_phasors,
    power_from_line_values,
    star_phase_values,
    unbalanced_phase_power,
)
from .ui_theme import create_window


def open_studio(parent=None):
    window = create_window(parent)
    window.title("Three-Phase Power Studio")
    window.geometry("850x820")
    root = ttk.Frame(window, padding=18)
    root.pack(fill="both", expand=True)
    ttk.Label(root, text="THREE-PHASE POWER STUDIO",
              font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(root, text="Balanced and unbalanced systems · RMS phasors · SI units").pack(anchor="w", pady=(2, 12))

    defaults = {
        "Line voltage (V)": "400", "Line current (A)": "10",
        "Power factor (0–1)": "0.8",
        "Active power for compensation (W)": "10000",
        "Frequency (Hz)": "50", "Initial power factor": "0.8",
        "Target power factor": "0.95",
    }
    fields = {}
    grid = ttk.Frame(root)
    grid.pack(fill="x")
    for index, (label, default) in enumerate(defaults.items()):
        row, col = divmod(index, 2)
        cell = ttk.Frame(grid, padding=4)
        cell.grid(row=row, column=col, sticky="ew")
        grid.columnconfigure(col, weight=1)
        ttk.Label(cell, text=label).pack(anchor="w")
        variable = tk.StringVar(value=default)
        ttk.Entry(cell, textvariable=variable).pack(fill="x")
        fields[label] = variable

    connection = tk.StringVar(value="star")
    sequence = tk.StringVar(value="ABC")
    options = ttk.Frame(root)
    options.pack(fill="x", pady=6)
    ttk.Label(options, text="Capacitor bank").pack(side="left")
    ttk.Combobox(options, textvariable=connection, values=("star", "delta"),
                 state="readonly", width=10).pack(side="left", padx=6)
    ttk.Label(options, text="Phase sequence").pack(side="left", padx=(14, 0))
    ttk.Combobox(options, textvariable=sequence, values=("ABC", "ACB"),
                 state="readonly", width=8).pack(side="left", padx=6)

    ttk.Label(root, text="Unbalanced phase currents (A), one per line: real,imag for A, B, C").pack(anchor="w")
    currents = tk.Text(root, height=3, bg="#1c293b", fg="#e5edf8")
    currents.insert("1.0", "10,0\n8,-2\n7,1")
    currents.pack(fill="x", pady=(3, 8))

    output = tk.Text(root, height=20, bg="#1c293b", fg="#e5edf8", wrap="word")
    output.pack(fill="both", expand=True, pady=8)
    status = tk.StringVar(value="Ready.")
    ttk.Label(root, textvariable=status).pack(anchor="w", before=output)
    last_snapshot = {}

    def calculate():
        try:
            values = {key: float(variable.get()) for key, variable in fields.items()}
            voltage = values["Line voltage (V)"]
            power = power_from_line_values(voltage, values["Line current (A)"],
                                           values["Power factor (0–1)"], sequence.get())
            phase = (star_phase_values if connection.get() == "star" else delta_phase_values)(
                voltage, values["Line current (A)"])
            compensation = compensation_capacitance(
                values["Active power for compensation (W)"], voltage,
                values["Frequency (Hz)"], values["Initial power factor"],
                values["Target power factor"], connection.get())

            phase_voltages = phase_sequence_phasors(voltage, sequence.get())
            line_voltages = line_to_line_phasors(phase_voltages)
            current_rows = []
            for line in currents.get("1.0", "end-1c").splitlines():
                if line.strip():
                    parts = [part.strip() for part in line.split(",")]
                    if len(parts) != 2:
                        raise ValueError("Each phase current line must contain real,imag.")
                    current_rows.append(complex(float(parts[0]), float(parts[1])))
            if len(current_rows) != 3:
                raise ValueError("Enter exactly three phase current phasors.")
            unbalanced = unbalanced_phase_power(
                phase_voltages, dict(zip(("A", "B", "C"), current_rows)))

            lines = [
                "BALANCED THREE-PHASE POWER",
                f"Apparent: {power['apparent_va'] / 1000:.6g} kVA",
                f"Active: {power['active_w'] / 1000:.6g} kW",
                f"Reactive: {power['reactive_var'] / 1000:.6g} kvar",
                f"Power factor: {power['power_factor']:.4g}",
                "", f"BALANCED {connection.get().upper()} PHASE VALUES",
                f"Phase voltage: {phase['phase_voltage_v']:.6g} V",
                f"Phase current: {phase['phase_current_a']:.6g} A",
                "", f"PHASE SEQUENCE: {sequence.get()}",
            ]
            for key, value in phase_voltages.items():
                lines.append(f"V{key}: {abs(value):.6g} ∠ {math.degrees(cmath.phase(value)):.4g}° V")
            lines.append("LINE-TO-LINE VOLTAGES")
            for key, value in line_voltages.items():
                lines.append(f"V{key}: {abs(value):.6g} ∠ {math.degrees(cmath.phase(value)):.4g}° V")
            lines.extend(["", "UNBALANCED LOAD POWER (PASSIVE SIGN CONVENTION)"])
            for key, value in zip(("A", "B", "C"), unbalanced["phase_complex_va"]):
                lines.append(f"Phase {key}: P={value.real:.6g} W, Q={value.imag:.6g} var")
            neutral = unbalanced["neutral_current"]
            lines.append(f"Neutral current: {abs(neutral):.6g} ∠ {math.degrees(cmath.phase(neutral)):.4g}° A")
            lines.extend([
                "", "POWER FACTOR CORRECTION (IDEAL)",
                f"Required bank: {compensation['required_kvar']:.6g} kvar",
                f"Capacitance per phase: {compensation['per_phase_capacitance_f'] * 1e6:.6g} µF",
                f"Connection: {compensation['connection']}",
                "", "Ideal estimate only. Verify voltage rating, harmonics, inrush, protection and applicable standards before installation.",
            ])
            output.delete("1.0", "end")
            output.insert("end", "\n".join(lines))
            last_snapshot.clear()
            last_snapshot.update(
                parameters={**values, "connection": connection.get(),
                            "phase_sequence": sequence.get(),
                            "phase_currents": [[item.real, item.imag] for item in current_rows]},
                results={
                    "balanced_power": power, "connection_phase_values": phase,
                    "compensation": compensation,
                    "phase_voltages": {key: [item.real, item.imag] for key, item in phase_voltages.items()},
                    "line_voltages": {key: [item.real, item.imag] for key, item in line_voltages.items()},
                    "phase_complex_va": [[item.real, item.imag] for item in unbalanced["phase_complex_va"]],
                    "total_complex_va": [unbalanced["total_complex_va"].real, unbalanced["total_complex_va"].imag],
                    "neutral_current": [neutral.real, neutral.imag],
                    "neutral_current_magnitude_a": abs(neutral),
                },
            )
            status.set("Three-phase analysis completed.")
        except (ValueError, TypeError, ArithmeticError, OverflowError) as error:
            status.set("Analysis failed.")
            messagebox.showerror("Invalid input", str(error), parent=window)

    def save_to_project():
        if not last_snapshot:
            messagebox.showinfo("Save to project", "Calculate values first.", parent=window)
            return
        saved = save_snapshot_dialog(window, title="Three-phase power analysis",
            module="Three Phase Studio", parameters=last_snapshot["parameters"],
            results=last_snapshot["results"])
        if saved:
            status.set("Saved calculation #" + str(saved) + " to project archive.")

    actions = ttk.Frame(root)
    actions.pack(fill="x", pady=4, before=output)
    ttk.Button(actions, text="Calculate three-phase values", command=calculate).pack(side="left", expand=True, fill="x")
    ttk.Button(actions, text="Save to project", command=save_to_project).pack(side="left", padx=6)
    calculate()
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_studio()
