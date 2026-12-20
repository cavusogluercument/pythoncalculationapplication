"""Tkinter workspace for AC phasor, power and frequency-sweep analysis."""

import tkinter as tk
from tkinter import messagebox, ttk

from .ac_circuit_solver import complex_power, frequency_sweep, polar, solve_ac
from .project_integration import save_snapshot_dialog
from .ui_theme import create_window


def open_studio(parent=None):
    window = create_window(parent)
    window.title("AC Circuit Solver — Phasor Analysis")
    window.geometry("1080x790")
    window.minsize(900, 650)
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="AC PHASOR & POWER ANALYSIS",
              font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Sinusoidal steady state · RMS phasors · SI units").pack(anchor="w", pady=(3, 10))
    frequency = tk.StringVar(value="50")
    nodes = tk.StringVar(value="0,in,out")
    output_node = tk.StringVar(value="out")
    sweep_start = tk.StringVar(value="10")
    sweep_stop = tk.StringVar(value="10000")
    sweep_count = tk.StringVar(value="80")

    fields_row = ttk.Frame(panel)
    fields_row.pack(fill="x")
    for label, variable, width in (
        ("Frequency (Hz)", frequency, 10), ("Nodes (include ground 0)", nodes, 24),
        ("Sweep output node", output_node, 14), ("Sweep start (Hz)", sweep_start, 10),
        ("Sweep stop (Hz)", sweep_stop, 10), ("Points", sweep_count, 7),
    ):
        box = ttk.Frame(fields_row)
        box.pack(side="left", padx=(0, 7))
        ttk.Label(box, text=label).pack(anchor="w")
        ttk.Entry(box, textvariable=variable, width=width).pack()

    columns = ttk.Frame(panel)
    columns.pack(fill="both", expand=True, pady=(10, 0))
    fields = {}
    examples = (
        ("Resistors (Ω)", "in,out,1000\nout,0,1000"),
        ("Inductors (H)", ""),
        ("Capacitors (F)", ""),
        ("Current sources (A; real,imag)", ""),
        ("Voltage sources (V; real,imag)", "in,0,12,0"),
    )
    for column, (title, example) in enumerate(examples):
        box = ttk.Frame(columns, padding=4)
        box.grid(row=0, column=column, sticky="nsew")
        columns.columnconfigure(column, weight=1)
        ttk.Label(box, text=title).pack(anchor="w")
        editor = tk.Text(box, height=7, width=19, wrap="none")
        editor.insert("1.0", example)
        editor.pack(fill="both", expand=True)
        fields[title] = editor

    output = tk.Text(panel, height=13, bg="#1c293b", fg="#e5edf8", wrap="word")
    output.pack(fill="both", expand=True, pady=10)
    status = tk.StringVar(value="Enter a circuit and solve.")
    ttk.Label(panel, textvariable=status).pack(anchor="w")
    last = {}

    def parse_rows(title, complex_value=False):
        rows = []
        for line in fields[title].get("1.0", "end-1c").splitlines():
            if not line.strip():
                continue
            parts = [part.strip() for part in line.split(",")]
            expected = 4 if complex_value else 3
            if len(parts) != expected:
                raise ValueError(f"{title}: expected {expected} comma-separated fields.")
            value = complex(float(parts[2]), float(parts[3])) if complex_value else float(parts[2])
            rows.append((parts[0], parts[1], value))
        return rows

    def circuit_inputs():
        return {
            "nodes": [item.strip() for item in nodes.get().split(",") if item.strip()],
            "resistors": parse_rows("Resistors (Ω)"),
            "inductors": parse_rows("Inductors (H)"),
            "capacitors": parse_rows("Capacitors (F)"),
            "current_sources": parse_rows("Current sources (A; real,imag)", True),
            "voltage_sources": parse_rows("Voltage sources (V; real,imag)", True),
        }

    def serialize_inputs(inputs):
        return {"nodes": inputs["nodes"], **{
            key: [[a, b, [value.real, value.imag]] if isinstance(value, complex) else [a, b, value]
                  for a, b, value in items]
            for key, items in inputs.items() if key != "nodes"
        }}

    def calculate():
        last.clear()
        try:
            inputs = circuit_inputs()
            result = solve_ac(inputs["nodes"], float(frequency.get()), **{
                key: value for key, value in inputs.items() if key != "nodes"
            })
            lines = [f"Frequency: {result['frequency_hz']:g} Hz · RMS phasors", "", "NODE VOLTAGES"]
            for node, value in result["node_voltages_rms"].items():
                magnitude, phase = polar(value)
                lines.append(f"{node}: {magnitude:.6g} ∠ {phase:.4g}° V ({value.real:.6g}{value.imag:+.6g}j)")
            lines.append("\nVOLTAGE SOURCE CURRENTS AND COMPLEX POWER (PASSIVE SIGN)")
            powers = []
            for index, (source, current) in enumerate(zip(inputs["voltage_sources"], result["voltage_source_currents_rms"]), 1):
                a, b, voltage = source
                power = complex_power(voltage, current)
                powers.append(power)
                lines.append(
                    f"V{index} {a}→{b}: I={abs(current):.6g} ∠ {polar(current)[1]:.4g}° A; "
                    f"P={power['active_w']:.6g} W, Q={power['reactive_var']:.6g} var, "
                    f"|S|={power['apparent_va']:.6g} VA, PF={power['power_factor']:.5g}"
                )
            output.delete("1.0", "end")
            output.insert("end", "\n".join(lines))
            last.update(parameters={"frequency_hz": float(frequency.get()), **serialize_inputs(inputs)}, results={
                "node_voltages_rms": {node: [value.real, value.imag] for node, value in result["node_voltages_rms"].items()},
                "voltage_source_currents_rms": [[value.real, value.imag] for value in result["voltage_source_currents_rms"]],
                "source_power": [{key: value for key, value in power.items() if key != "complex_va"} for power in powers],
            })
            status.set("AC solution completed.")
        except (ValueError, TypeError, ArithmeticError, OverflowError) as error:
            status.set("Analysis failed.")
            messagebox.showerror("AC circuit input error", str(error), parent=window)

    def run_sweep():
        last.clear()
        try:
            inputs = circuit_inputs()
            start, stop, count = float(sweep_start.get()), float(sweep_stop.get()), int(sweep_count.get())
            if start <= 0 or stop <= start or count < 2 or count > 2000:
                raise ValueError("Sweep requires 0 < start < stop and 2–2000 points.")
            frequencies = [float(value) for value in __import__("numpy").geomspace(start, stop, count)]
            result = frequency_sweep(inputs["nodes"], frequencies, **{
                key: value for key, value in inputs.items() if key != "nodes"
            }, output_node=output_node.get())
            import matplotlib.pyplot as plt
            figure, axes = plt.subplots(2, 1, sharex=True, figsize=(8, 6))
            axes[0].semilogx(result["frequency_hz"], result["magnitude"])
            axes[0].set_ylabel("Magnitude (V RMS)")
            axes[0].grid(True, which="both", alpha=0.3)
            axes[1].semilogx(result["frequency_hz"], result["phase_deg"])
            axes[1].set_ylabel("Phase (degrees)")
            axes[1].set_xlabel("Frequency (Hz)")
            axes[1].grid(True, which="both", alpha=0.3)
            figure.suptitle(f"Frequency response at node {output_node.get()}")
            figure.tight_layout()
            plt.show()
            last.clear()
            last.update(parameters={"sweep_start_hz": start, "sweep_stop_hz": stop,
                                    "points": count, "output_node": output_node.get(), **serialize_inputs(inputs)},
                        results=result)
            status.set("Frequency sweep completed and can be archived.")
        except (ValueError, TypeError, ArithmeticError, OverflowError) as error:
            messagebox.showerror("Frequency sweep", str(error), parent=window)

    def save_to_project():
        if not last:
            messagebox.showinfo("Save to project", "Run an AC analysis or sweep first.", parent=window)
            return
        saved = save_snapshot_dialog(window, title="AC phasor and frequency analysis",
            module="AC Phasor & Power Analysis", parameters=last["parameters"], results=last["results"])
        if saved:
            status.set(f"Saved calculation #{saved} to project archive.")

    actions = ttk.Frame(panel)
    actions.pack(fill="x")
    ttk.Button(actions, text="Solve AC circuit", command=calculate).pack(side="left")
    ttk.Button(actions, text="Frequency sweep", command=run_sweep).pack(side="left", padx=6)
    ttk.Button(actions, text="Save to project", command=save_to_project).pack(side="left")
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_studio()
