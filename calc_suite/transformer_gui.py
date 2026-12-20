"""Transformer ratio, equivalent circuit and performance workspace."""

import tkinter as tk
from tkinter import messagebox, ttk

from .project_integration import save_snapshot_dialog
from .transformer import (
    copper_loss,
    efficiency,
    ideal_secondary_voltage,
    referred_impedance,
    voltage_regulation_percent,
)
from .ui_theme import create_window


def open_studio(parent=None):
    window = create_window(parent)
    window.title("Transformer Analysis Studio")
    window.geometry("850x700")
    root = ttk.Frame(window, padding=16)
    root.pack(fill="both", expand=True)
    ttk.Label(root, text="TRANSFORMER ANALYSIS STUDIO", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(root, text="Ideal ratio · Equivalent circuit · Approximate regulation · Losses and efficiency").pack(anchor="w", pady=(3, 12))

    defaults = {
        "Primary voltage (V)": "2300",
        "Primary turns": "1000",
        "Secondary turns": "100",
        "Rated secondary voltage (V)": "230",
        "Load current (A)": "10",
        "Equivalent resistance (Ω)": "0.5",
        "Equivalent reactance (Ω)": "1.0",
        "Power factor (0–1)": "0.8",
        "Output power (W)": "2000",
        "Core loss (W)": "30",
        "Equivalent resistance for copper loss (Ω)": "0.5",
    }
    variables = {}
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
        variables[label] = variable

    load_type = tk.StringVar(value="lagging")
    ttk.Label(root, text="Load power-factor type").pack(anchor="w", pady=(8, 2))
    ttk.Combobox(root, textvariable=load_type, values=("lagging", "leading", "unity"),
                 state="readonly").pack(fill="x")
    output = tk.Text(root, height=16, bg="#1c293b", fg="#e5edf8", wrap="word")
    last_snapshot = {}
    output.pack(fill="both", expand=True, pady=10)

    def calculate():
        try:
            v = {key: float(value.get()) for key, value in variables.items()}
            secondary = ideal_secondary_voltage(v["Primary voltage (V)"],
                                                v["Primary turns"], v["Secondary turns"])
            regulation = voltage_regulation_percent(
                v["Equivalent resistance (Ω)"], v["Equivalent reactance (Ω)"],
                v["Load current (A)"], v["Rated secondary voltage (V)"],
                v["Power factor (0–1)"], load_type.get())
            copper = copper_loss(v["Load current (A)"],
                                 v["Equivalent resistance for copper loss (Ω)"])
            performance = efficiency(v["Output power (W)"], v["Core loss (W)"], copper)
            referred = referred_impedance(
                complex(v["Equivalent resistance (Ω)"], v["Equivalent reactance (Ω)"]),
                v["Primary turns"] / v["Secondary turns"])
            last_snapshot["parameters"] = {**v, "load_type": load_type.get()}
            last_snapshot["results"] = {"secondary_voltage_v": secondary, "regulation_percent": regulation, "copper_loss_w": copper, "performance": performance, "referred_impedance_ohm": [referred.real, referred.imag]}
            output.delete("1.0", "end")
            output.insert("end", "IDEAL TRANSFORMER\n")
            output.insert("end", f"  Turns ratio Np/Ns: {v['Primary turns'] / v['Secondary turns']:.6g}\n")
            output.insert("end", f"  Ideal secondary voltage: {secondary:.6g} V\n")
            output.insert("end", f"  Equivalent impedance referred to primary: {referred.real:.6g} + j{referred.imag:.6g} Ω\n\n")
            output.insert("end", "APPROXIMATE VOLTAGE REGULATION\n")
            output.insert("end", f"  {regulation:.6g} % ({load_type.get()} power factor)\n\n")
            output.insert("end", "LOSSES AND EFFICIENCY\n")
            output.insert("end", f"  Copper loss: {copper:.6g} W\n")
            output.insert("end", f"  Core loss: {v['Core loss (W)']:.6g} W\n")
            output.insert("end", f"  Total losses: {performance['total_losses_w']:.6g} W\n")
            output.insert("end", f"  Efficiency: {performance['efficiency_percent']:.5g} %\n\n")
            output.insert("end", "Approximate equivalent-circuit results. Use parameters referred to the same side. Validate against nameplate and test data before design or operation.")
        except (ValueError, OverflowError, ZeroDivisionError) as error:
            messagebox.showerror("Invalid transformer input", str(error))

    def save_to_project():
        if not last_snapshot:
            messagebox.showinfo("Save to project", "Analyze the transformer first.", parent=window)
            return
        saved = save_snapshot_dialog(window, title="Transformer performance analysis",
            module="Transformer Studio", parameters=last_snapshot["parameters"],
            results=last_snapshot["results"])
        if saved:
            messagebox.showinfo("Project archive", "Saved calculation #" + str(saved), parent=window)

    ttk.Button(root, text="Analyze transformer", command=calculate).pack(fill="x", before=output)
    ttk.Button(root, text="Save to project", command=save_to_project).pack(fill="x", pady=4, before=output)
    calculate()
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_studio()
