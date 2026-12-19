"""Desktop symbolic algebra workspace."""

import tkinter as tk
from tkinter import ttk

import sympy as sp

from .algebra import calculate


def open_algebra(parent=None):
    window = tk.Toplevel(parent) if parent else tk.Tk()
    window.title("Algebra Studio")
    window.geometry("760x520")
    panel = ttk.Frame(window, padding=20)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="ALGEBRA STUDIO", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    mode = tk.StringVar(value="Solve equation")
    ttk.Combobox(panel, textvariable=mode, state="readonly", values=(
        "Solve equation", "Factor", "Expand", "Simplify", "Partial fractions"
    )).pack(fill="x", pady=8)
    entry = ttk.Entry(panel)
    entry.insert(0, "x^2-5*x+6=0")
    entry.pack(fill="x", pady=8)
    output = tk.Text(panel, bg="#1c293b", fg="#e5edf8", wrap="word")

    def run():
        output.delete("1.0", "end")
        try:
            result = calculate(mode.get(), entry.get())
            output.insert("end", sp.pretty(result) + "\n\n" + str(result))
        except (ValueError, SyntaxError, ArithmeticError, NotImplementedError) as error:
            output.insert("end", f"Error: {error}")

    ttk.Button(panel, text="Calculate", command=run).pack(fill="x", pady=8)
    output.pack(fill="both", expand=True)
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_algebra()
