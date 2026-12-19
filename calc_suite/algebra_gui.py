"""Desktop symbolic algebra workspace."""

import tkinter as tk
from tkinter import ttk

import sympy as sp

from .algebra import calculate
from .equation_solver import solve_linear_system, solve_polynomial


def open_algebra(parent=None):
    window = tk.Toplevel(parent) if parent else tk.Tk()
    window.title("Algebra Studio")
    window.geometry("760x520")
    panel = ttk.Frame(window, padding=20)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="ALGEBRA STUDIO", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    mode = tk.StringVar(value="Solve equation")
    ttk.Combobox(panel, textvariable=mode, state="readonly", values=(
        "Solve equation", "Polynomial roots", "Linear system (one equation per line)", "Factor", "Expand", "Simplify", "Partial fractions"
    )).pack(fill="x", pady=8)
    entry = tk.Text(panel, height=4, bg="#1c293b", fg="#e5edf8", insertbackground="white")
    entry.insert("1.0", "x^2-5*x+6=0")
    entry.pack(fill="x", pady=8)
    output = tk.Text(panel, bg="#1c293b", fg="#e5edf8", wrap="word")

    def run():
        output.delete("1.0", "end")
        try:
            operation = mode.get()
            if operation == "Polynomial roots":
                roots, factor, degree = solve_polynomial(entry.get("1.0", "end-1c"))
                result = f"Degree: {degree}\\nFactorization: {factor}\\nRoots: {roots}"
            elif operation == "Linear system (one equation per line)":
                equations = [line.strip() for line in entry.get().splitlines() if line.strip()]
                solution, matrix, vector = solve_linear_system(equations)
                result = f"Matrix A:\\n{sp.pretty(matrix)}\\n\\nVector b:\\n{sp.pretty(vector)}\\n\\nSolution: {solution}"
            else:
                result = sp.pretty(calculate(operation, entry.get())) + "\\n\\n" + str(calculate(operation, entry.get()))
            output.insert("end", str(result))
        except (ValueError, SyntaxError, ArithmeticError, NotImplementedError) as error:
            output.insert("end", f"Error: {error}")

    ttk.Button(panel, text="Calculate", command=run).pack(fill="x", pady=8)
    output.pack(fill="both", expand=True)
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_algebra()
