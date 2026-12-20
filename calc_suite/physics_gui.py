"""Physics calculator workspace."""

import math
import tkinter as tk
from tkinter import ttk

from . import physical as m
from .ui_theme import create_window

TOOLS = {
    "Gravitational force": (m.gravitational_force, ("Mass 1 (kg)", "Mass 2 (kg)", "Distance (m)"), "N"),
    "Projectile range": (m.projectile_range, ("Speed (m/s)", "Angle (degrees)"), "m"),
    "Photon energy": (m.photon_energy, ("Wavelength (m)",), "J"),
}


def open_physics(parent=None):
    window = create_window(parent)
    window.title("Physics Studio")
    window.geometry("720x520")
    panel = ttk.Frame(window, padding=20)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="PHYSICS", font=("Segoe UI", 20, "bold")).pack(anchor="w")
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
    open_physics()
