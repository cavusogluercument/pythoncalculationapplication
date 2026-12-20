"""Tkinter interface for the DC MNA circuit solver."""

import tkinter as tk
from tkinter import messagebox, ttk

from .circuit_solver import solve_dc
from .project_integration import save_snapshot_dialog
from .ui_theme import create_window


def open_studio(parent=None):
    window = create_window(parent)
    window.title("DC Circuit Solver — MNA")
    window.geometry("900x680")
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="DC CIRCUIT SOLVER", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(panel, text="One component per line. Format: node_a,node_b,value (SI units).").pack(anchor="w", pady=(4, 10))
    nodes = tk.StringVar(value="0,in,out")
    ttk.Label(panel, text="Nodes (comma-separated; include ground 0)").pack(anchor="w")
    ttk.Entry(panel, textvariable=nodes).pack(fill="x", pady=(0, 8))
    columns = ttk.Frame(panel)
    columns.pack(fill="both", expand=True)
    fields = {}
    for column, (title, example) in enumerate((
        ("Resistors (Ω)", "in,out,1000\nout,0,1000"),
        ("Current sources (A)", "0,in,0.01"),
        ("Voltage sources (V)", "in,0,12"),
    )):
        box = ttk.Frame(columns, padding=5)
        box.grid(row=0, column=column, sticky="nsew")
        columns.columnconfigure(column, weight=1)
        ttk.Label(box, text=title).pack(anchor="w")
        editor = tk.Text(box, height=10, width=26, wrap="none")
        editor.insert("1.0", example)
        editor.pack(fill="both", expand=True)
        fields[title] = editor
    output = tk.Text(panel, height=14, bg="#1c293b", fg="#e5edf8", wrap="word")
    output.pack(fill="both", expand=True, pady=10)

    def parse_rows(title):
        rows = []
        for line in fields[title].get("1.0", "end-1c").splitlines():
            if not line.strip():
                continue
            parts = [part.strip() for part in line.split(",")]
            if len(parts) != 3:
                raise ValueError(f"{title}: each row needs node_a,node_b,value.")
            rows.append((parts[0], parts[1], float(parts[2])))
        return rows

    last = {}

    def calculate():
        last.clear()
        output.delete("1.0", "end")
        try:
            node_list = [item.strip() for item in nodes.get().split(",") if item.strip()]
            inputs = {"nodes": node_list, "resistors": parse_rows("Resistors (Ω)"),
                      "current_sources": parse_rows("Current sources (A)"),
                      "voltage_sources": parse_rows("Voltage sources (V)")}
            result = solve_dc(**inputs)
            last.update(parameters=inputs, results=result)
            output.delete("1.0", "end")
            output.insert("end", "Node voltages (V)\n")
            for node, voltage in result["node_voltages"].items():
                output.insert("end", f"  {node}: {voltage:.9g}\n")
            output.insert("end", "\nVoltage-source currents (A)\n")
            for index, current in enumerate(result["voltage_source_currents"], 1):
                output.insert("end", f"  V{index}: {current:.9g}\n")
            output.insert("end", "\nResistor currents (A), positive a → b\n")
            for a, b, current in result["resistor_currents"]:
                output.insert("end", f"  {a} → {b}: {current:.9g}\n")
        except (ValueError, OverflowError) as error:
            messagebox.showerror("Circuit input error", str(error))

    def archive():
        if not last:
            messagebox.showinfo("Save to project", "Solve a circuit first.", parent=window)
            return
        save_snapshot_dialog(window, title="DC circuit analysis", module="DC Circuit Solver", **last)

    ttk.Button(panel, text="Solve DC circuit", command=calculate).pack(fill="x", before=columns)
    ttk.Button(panel, text="Save to project", command=archive).pack(fill="x", pady=4, before=columns)
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_studio()
