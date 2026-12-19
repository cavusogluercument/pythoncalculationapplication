"""Desktop symbolic algebra workspace."""

import tkinter as tk
from tkinter import messagebox, ttk

import sympy as sp

from .algebra import calculate
from .equation_solver import (linear_system_steps, polynomial_solution_steps, solve_linear_system, solve_polynomial)
from .project_integration import save_snapshot_dialog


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
    status = tk.StringVar(value="Enter an equation or system.")
    last_snapshot = {}

    def run():
        last_snapshot.clear()
        output.delete("1.0", "end")
        try:
            operation = mode.get()
            if operation == "Polynomial roots":
                source = entry.get("1.0", "end-1c")
                roots, factor, degree = solve_polynomial(source)
                result = f"Degree: {degree}\\nFactorization: {factor}\\nRoots: {roots}"
                last_snapshot.update(parameters={"operation": operation, "equation": source}, results={"degree": int(degree), "factorization": str(factor), "roots": [str(root) for root in roots]})
            elif operation == "Linear system (one equation per line)":
                equations = [line.strip() for line in entry.get().splitlines() if line.strip()]
                solution, matrix, vector = solve_linear_system(equations)
                result = f"Matrix A:\\n{sp.pretty(matrix)}\\n\\nVector b:\\n{sp.pretty(vector)}\\n\\nSolution: {solution}"
                last_snapshot.update(parameters={"operation": operation, "equations": equations}, results={"matrix": str(matrix), "vector": str(vector), "solution": str(solution)})
            else:
                result = sp.pretty(calculate(operation, entry.get())) + "\\n\\n" + str(calculate(operation, entry.get()))
            output.insert("end", str(result))
            status.set("Calculation completed.")
        except (ValueError, SyntaxError, ArithmeticError, NotImplementedError) as error:
            output.insert("end", f"Error: {error}")

    ttk.Label(panel, textvariable=status).pack(anchor="w")
    actions = ttk.Frame(panel)
    actions.pack(fill="x", pady=8)
    ttk.Button(actions, text="Calculate", command=run).pack(side="left", fill="x", expand=True)
    ttk.Button(actions, text="Solution steps", command=show_steps).pack(side="left", padx=5)
    ttk.Button(actions, text="Save to project", command=save_to_project).pack(side="left")
    output.pack(fill="both", expand=True)
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_algebra()
