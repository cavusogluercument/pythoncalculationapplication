"""Dark desktop calculator using the Python standard library."""

import tkinter as tk
from tkinter import ttk

from . import core, engineering

OPERATIONS = {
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
    root.geometry("760x580")
    root.minsize(540, 480)
    root.configure(bg="#101827")
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background="#101827", foreground="#e5edf8", font=("Segoe UI", 11))
    style.configure("TEntry", fieldbackground="#263449", foreground="white")
    style.configure("TCombobox", fieldbackground="#263449", foreground="white")
    style.configure("TButton", background="#334d70", foreground="white", padding=10)
    panel = ttk.Frame(root, padding=24)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="CALCULATION SUITE", font=("Segoe UI", 22, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Mathematics / Science / Engineering").pack(anchor="w", pady=(0, 16))
    choice = tk.StringVar(value="Addition")
    selector = ttk.Combobox(panel, textvariable=choice, values=list(OPERATIONS), state="readonly")
    selector.pack(fill="x")
    fields = ttk.Frame(panel)
    fields.pack(fill="x", pady=12)
    entries = []
    result = tk.StringVar(value="Ready")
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
            answer = function(*values)
            output = f"{answer:.10g}" if isinstance(answer, float) else str(answer)
            result.set(f"{output} {unit}".strip())
            history.insert(0, f"{choice.get()}: {result.get()}")
        except (ValueError, ArithmeticError) as error:
            result.set(f"Error: {error}")

    selector.bind("<<ComboboxSelected>>", rebuild)
    ttk.Button(panel, text="Calculate", command=calculate).pack(fill="x")
    ttk.Label(panel, textvariable=result, font=("Segoe UI", 15, "bold"), wraplength=480).pack(pady=12)
    ttk.Label(panel, text="Session history").pack(anchor="w")
    history.pack(fill="both", expand=True)
    rebuild()
    root.mainloop()


if __name__ == "__main__":
    run()
