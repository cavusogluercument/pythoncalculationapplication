"""Chemistry calculator workspace."""

import math
from .ui_theme import create_window
import tkinter as tk
from tkinter import ttk

from . import physical as m

TOOLS = {
    "Molarity": (m.molarity, ("Amount (mol)", "Volume (L)"), "mol/L"),
    "Dilution stock volume": (m.dilution_volume, ("Stock concentration", "Target concentration", "Final volume"), "same volume unit"),
    "pH": (m.ph, ("Hydrogen ion activity (dimensionless)",), ""),
    "Mass to moles": (m.mass_to_moles, ("Mass (g)", "Molar mass (g/mol)"), "mol"),
}


def open_chemistry(parent=None):
    window = create_window(parent)
    window.title("Chemistry Studio")
    window.geometry("720x520")
    panel = ttk.Frame(window, padding=20)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="CHEMISTRY", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    choice = tk.StringVar(value=next(iter(TOOLS)))
    selector = ttk.Combobox(panel, textvariable=choice, values=list(TOOLS), state="readonly")
    selector.pack(fill="x", pady=10)
    fields = ttk.Frame(panel)
    fields.pack(fill="x")
    entries = []
    result = tk.StringVar()

    def rebuild(event=None):
        for child in fields.winfo_children():
            child.destroy()
        entries.clear()
        result.set("")
        for label in TOOLS[choice.get()][1]:
            ttk.Label(fields, text=label).pack(anchor="w")
            entry = ttk.Entry(fields)
            entry.pack(fill="x", pady=3)
            entries.append(entry)

    def calculate():
        try:
            values = [float(entry.get()) for entry in entries]
            if not all(map(math.isfinite, values)):
                raise ValueError("Inputs must be finite.")
            function, _, unit = TOOLS[choice.get()]
            result.set(f"{function(*values):.8g} {unit}")
        except (ValueError, ArithmeticError) as error:
            result.set(str(error))

    selector.bind("<<ComboboxSelected>>", rebuild)
    ttk.Button(panel, text="Calculate", command=calculate).pack(fill="x", pady=12)
    ttk.Label(panel, textvariable=result, font=("Segoe UI", 16), wraplength=650).pack()
    rebuild()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_chemistry()
