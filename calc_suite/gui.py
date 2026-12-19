"""Dark desktop calculator using the Python standard library."""

import csv
import math
import tkinter as tk
from datetime import datetime, timezone
from tkinter import filedialog, messagebox, ttk

from . import core, engineering, science

OPERATIONS = {
    "Kinetic energy": (science.kinetic_energy, ("Mass (kg)", "Velocity (m/s)"), "J"),
    "Ideal gas pressure": (science.ideal_gas_pressure, ("Moles", "Temperature (K)", "Volume (m³)"), "Pa"),
    "Logarithm": (science.logarithm, ("Value", "Base"), ""),
    "Sine": (science.sine_degrees, ("Angle (degrees)",), ""),
    "Cosine": (lambda angle: math.cos(math.radians(angle)), ("Angle (degrees)",), ""),
    "Square root": (math.sqrt, ("Value",), ""),
    "Exponential": (math.exp, ("Value",), ""),
    "Subtraction": (core.subtract, ("A", "B"), ""),
    "Multiplication": (core.multiply, ("A", "B"), ""),
    "Ohm voltage": (core.ohms_law_voltage, ("Current (A)", "Resistance (Ω)"), "V"),
    "Addition": (core.add, ("A", "B"), ""),
    "Division": (core.divide, ("Dividend", "Divisor"), ""),
    "Triangle area": (core.triangle_area, ("Base (m)", "Height (m)"), "m²"),
    "Hypotenuse": (core.hypotenuse, ("A (m)", "B (m)"), "m"),
    "Quadratic roots": (core.quadratic_roots, ("a", "b", "c"), ""),
    "DC power": (engineering.power, ("Voltage (V)", "Current (A)"), "W"),
    "Parallel resistance": (engineering.parallel_resistance, ("R1 (Ω)", "R2 (Ω)"), "Ω"),
    "RC cutoff": (engineering.rc_cutoff, ("Resistance (Ω)", "Capacitance (F)"), "Hz"),
    "LC resonance": (engineering.lc_resonance, ("Inductance (H)", "Capacitance (F)"), "Hz"),
    "Half-life": (core.half_life_remaining, ("Initial amount", "Half-life", "Elapsed time"), ""),
}


def run() -> None:
    root = tk.Tk()
    root.title("Python Calculation Suite")
    root.geometry("900x700")
    root.minsize(620, 560)
    root.configure(bg="#101827")
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background="#101827", foreground="#e5edf8", font=("Segoe UI", 11))
    style.configure("TEntry", fieldbackground="#263449", foreground="white")
    style.configure("TCombobox", fieldbackground="#263449", foreground="white")
    style.configure("TButton", background="#087e8b", foreground="white", padding=12)
    style.map("TButton", background=[("active", "#0c9ba8")])
    style.configure("Result.TLabel", foreground="#5eead4", font=("Segoe UI", 20, "bold"))
    panel = ttk.Frame(root, padding=24)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="∑  CALCULATION SUITE", font=("Segoe UI", 22, "bold")).pack(anchor="w")
    ttk.Label(panel, text="SCIENTIFIC & ENGINEERING TOOLKIT  •  DESKTOP").pack(anchor="w", pady=(0, 16))
    ttk.Separator(panel).pack(fill="x", pady=(0, 14))
    ttk.Label(panel, text="SELECT CALCULATION").pack(anchor="w", pady=(0, 6))
    choice = tk.StringVar(value="Addition")
    selector = ttk.Combobox(panel, textvariable=choice, values=list(OPERATIONS), state="readonly")
    selector.pack(fill="x")
    fields = ttk.Frame(panel)
    fields.pack(fill="x", pady=12)
    entries = []
    result = tk.StringVar(value="Ready")
    records = []
    history = tk.Listbox(panel, bg="#1c293b", fg="white", height=6)

    def rebuild(_event=None):
        for child in fields.winfo_children():
            child.destroy()
        entries.clear()
        for label in OPERATIONS[choice.get()][1]:
            ttk.Label(fields, text=label).pack(anchor="w")
            entry = ttk.Entry(fields)
            entry.pack(fill="x", pady=(0, 6))
            entries.append(entry)
        result.set("Ready")

    def calculate():
        function, _, unit = OPERATIONS[choice.get()]
        try:
            values = [float(entry.get().replace(",", ".")) for entry in entries]
            if not all(map(math.isfinite, values)):
                raise ValueError("Inputs must be finite.")
            answer = function(*values)
            output = f"{answer:.10g}" if isinstance(answer, float) else str(answer)
            result.set(f"{output} {unit}".strip())
            history.insert(0, f"{choice.get()}: {result.get()}")
            records.append((datetime.now(timezone.utc).isoformat(), choice.get(), str(values), result.get()))
        except (ValueError, ArithmeticError) as error:
            result.set(f"Error: {error}")

    selector.bind("<<ComboboxSelected>>", rebuild)
    ttk.Button(panel, text="Calculate", command=calculate).pack(fill="x")
    ttk.Label(panel, textvariable=result, style="Result.TLabel", wraplength=480).pack(pady=12)
    ttk.Label(panel, text="Session history").pack(anchor="w")
    history.pack(fill="both", expand=True)
    footer = ttk.Frame(panel)
    footer.pack(fill="x", pady=(12, 0))
    ttk.Button(footer, text="Copy result", command=lambda: copy_result()).pack(side="left")
    ttk.Button(footer, text="Clear history", command=lambda: clear_history()).pack(side="right")

    ttk.Button(footer, text="Export CSV", command=lambda: export_csv()).pack(side="left", padx=8)

    def clear_history():
        history.delete(0, tk.END)
        records.clear()

    def export_csv():
        if not records:
            messagebox.showinfo("Export", "No calculations to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(("UTC time", "Operation", "Inputs", "Result"))
                writer.writerows(records)
        except OSError as error:
            messagebox.showerror("Export failed", str(error))
        else:
            messagebox.showinfo("Export", "Calculation history saved.")

    def copy_result():
        root.clipboard_clear()
        root.clipboard_append(result.get())

    root.bind("<Return>", lambda _event: calculate())
    rebuild()
    root.mainloop()


if __name__ == "__main__":
    run()
