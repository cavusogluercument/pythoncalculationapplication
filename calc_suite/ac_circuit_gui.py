"""Tkinter workspace for single-frequency AC phasor circuit analysis."""

import tkinter as tk
from tkinter import messagebox, ttk

from .ac_circuit_solver import polar, solve_ac

from .project_integration import save_snapshot_dialog

def open_studio():
    window = tk.Tk()
    window.title("AC Circuit Solver — Phasor Analysis")
    window.geometry("960x700")
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="AC CIRCUIT SOLVER", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Sinusoidal steady state · RMS phasors · SI units").pack(anchor="w", pady=(3, 10))
    frequency = tk.StringVar(value="50")
    ttk.Label(panel, text="Frequency (Hz)").pack(anchor="w")
    ttk.Entry(panel, textvariable=frequency).pack(fill="x", pady=(0, 8))
    nodes = tk.StringVar(value="0,in,out")
    ttk.Label(panel, text="Nodes (comma-separated; include ground 0)").pack(anchor="w")
    ttk.Entry(panel, textvariable=nodes).pack(fill="x", pady=(0, 8))
    columns = ttk.Frame(panel)
    columns.pack(fill="both", expand=True)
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
        editor = tk.Text(box, height=9, width=19, wrap="none")
        editor.insert("1.0", example)
        editor.pack(fill="both", expand=True)
        fields[title] = editor
    output = tk.Text(panel, height=13, bg="#1c293b", fg="#e5edf8", wrap="word")
    output.pack(fill="both", expand=True, pady=10)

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

    def calculate():
        try:
            result = solve_ac(
                [item.strip() for item in nodes.get().split(",") if item.strip()],
                float(frequency.get()),
                resistors=parse_rows("Resistors (Ω)"),
                inductors=parse_rows("Inductors (H)"),
                capacitors=parse_rows("Capacitors (F)"),
                current_sources=parse_rows("Current sources (A; real,imag)", True),
                voltage_sources=parse_rows("Voltage sources (V; real,imag)", True),
            )
            output.delete("1.0", "end")
            output.insert("end", f"Frequency: {result['frequency_hz']:g} Hz (RMS phasors)\n\nNode voltages\n")
            for node, value in result["node_voltages_rms"].items():
                magnitude, phase = polar(value)
                output.insert("end", f"  {node}: {magnitude:.6g} ∠ {phase:.4g}° V  ({value.real:.6g}{value.imag:+.6g}j)\n")
            output.insert("end", "\nVoltage-source currents (MNA reference direction)\n")
            for index, value in enumerate(result["voltage_source_currents_rms"], 1):
                magnitude, phase = polar(value)
                output.insert("end", f"  V{index}: {magnitude:.6g} ∠ {phase:.4g}° A\n")
        except (ValueError, OverflowError) as error:
            messagebox.showerror("AC circuit input error", str(error))

    ttk.Button(panel, text="Solve AC circuit", command=calculate).pack(fill="x")
    window.mainloop()


if __name__ == "__main__":
    open_studio()
