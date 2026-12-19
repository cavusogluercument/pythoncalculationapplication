"""Three-phase power and power-factor correction workspace."""

import tkinter as tk
from tkinter import messagebox
from .project_integration import save_snapshot_dialog
from tkinter import messagebox, ttk

from .three_phase import (
    compensation_capacitance,
    delta_phase_values,
    power_from_line_values,
    star_phase_values,
)


def open_studio():
    window = tk.Tk()
    window.title("Three-Phase Power Studio")
    window.geometry("780x650")
    root = ttk.Frame(window, padding=18)
    root.pack(fill="both", expand=True)
    ttk.Label(root, text="THREE-PHASE POWER STUDIO", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(root, text="Balanced three-phase calculations · RMS values · SI units").pack(anchor="w", pady=(2, 14))

    fields = {}
    defaults = {
        "Line voltage (V)": "400",
        "Line current (A)": "10",
        "Power factor (0–1)": "0.8",
        "Active power for compensation (W)": "10000",
        "Frequency (Hz)": "50",
        "Initial power factor": "0.8",
        "Target power factor": "0.95",
    }
    grid = ttk.Frame(root)
    grid.pack(fill="x")
    for index, (label, default) in enumerate(defaults.items()):
        row, col = divmod(index, 2)
        cell = ttk.Frame(grid, padding=5)
        cell.grid(row=row, column=col, sticky="ew")
        grid.columnconfigure(col, weight=1)
        ttk.Label(cell, text=label).pack(anchor="w")
        variable = tk.StringVar(value=default)
        ttk.Entry(cell, textvariable=variable).pack(fill="x")
        fields[label] = variable

    connection = tk.StringVar(value="star")
    ttk.Label(root, text="Capacitor bank connection").pack(anchor="w", pady=(10, 2))
    ttk.Combobox(root, textvariable=connection, values=("star", "delta"),
                 state="readonly").pack(fill="x")
    output = tk.Text(root, height=17, bg="#1c293b", fg="#e5edf8", wrap="word")
    last_snapshot = {}
    output.pack(fill="both", expand=True, pady=12)

    def calculate():
        try:
            values = {key: float(variable.get()) for key, variable in fields.items()}
            power = power_from_line_values(values["Line voltage (V)"],
                                           values["Line current (A)"],
                                           values["Power factor (0–1)"])
            phase = (star_phase_values if connection.get() == "star" else delta_phase_values)(
                values["Line voltage (V)"], values["Line current (A)"])
            compensation = compensation_capacitance(
                values["Active power for compensation (W)"],
                values["Line voltage (V)"], values["Frequency (Hz)"],
                values["Initial power factor"], values["Target power factor"],
                connection.get())
            last_snapshot["parameters"] = {**values, "connection": connection.get()}
            last_snapshot["results"] = {"power": power, "phase": phase, "compensation": compensation}
            output.delete("1.0", "end")
            output.insert("end", "TOTAL THREE-PHASE POWER\n")
            output.insert("end", f"  Apparent power: {power['apparent_va'] / 1000:.6g} kVA\n")
            output.insert("end", f"  Active power: {power['active_w'] / 1000:.6g} kW\n")
            output.insert("end", f"  Reactive power: {power['reactive_var'] / 1000:.6g} kvar\n")
            output.insert("end", f"  Power factor: {power['power_factor']:.4g}\n\n")
            output.insert("end", f"BALANCED {connection.get().upper()} PHASE VALUES\n")
            output.insert("end", f"  Phase voltage: {phase['phase_voltage_v']:.6g} V\n")
            output.insert("end", f"  Phase current: {phase['phase_current_a']:.6g} A\n\n")
            output.insert("end", "POWER FACTOR CORRECTION (IDEAL)\n")
            output.insert("end", f"  Required bank: {compensation['required_kvar']:.6g} kvar\n")
            output.insert("end", f"  Capacitance per phase: {compensation['per_phase_capacitance_f'] * 1e6:.6g} µF\n")
            output.insert("end", f"  Connection: {compensation['connection']}\n\n")
            output.insert("end", "Sizing is an ideal estimate. Verify voltage rating, harmonics, inrush, protection and applicable standards before installation.")
        except (ValueError, OverflowError) as error:
            messagebox.showerror("Invalid input", str(error))

    def save_to_project():
        if not last_snapshot:
            messagebox.showinfo("Save to project", "Calculate values first.", parent=window)
            return
        saved = save_snapshot_dialog(window, title="Three-phase power analysis",
            module="Three Phase Studio", parameters=last_snapshot["parameters"],
            results=last_snapshot["results"])
        if saved:
            messagebox.showinfo("Project archive", "Saved calculation #" + str(saved), parent=window)

    ttk.Button(root, text="Calculate three-phase values", command=calculate).pack(fill="x")
    ttk.Button(root, text="Save to project", command=save_to_project).pack(fill="x", pady=4)
    calculate()
    window.mainloop()


if __name__ == "__main__":
    open_studio()
