"""Desktop symbolic algebra and equation-solving workspace."""

import tkinter as tk
from tkinter import messagebox, ttk

import sympy as sp

from .algebra import calculate
from .equation_solver import (
    linear_system_steps,
    polynomial_solution_steps,
    solve_linear_system,
    solve_polynomial,
)
from .project_integration import save_snapshot_dialog
from .ui_theme import create_window


def open_algebra(parent=None):
    window = create_window(parent)
    window.title("Algebra Studio")
    window.geometry("820x620")
    panel = ttk.Frame(window, padding=20)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="ALGEBRA STUDIO", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    mode = tk.StringVar(value="Linear system (one equation per line)")
    variables = tk.StringVar(value="x,y,z")
    ttk.Combobox(
        panel, textvariable=mode, state="readonly",
        values=("Solve equation", "Polynomial roots",
                "Linear system (one equation per line)", "Factor", "Expand",
                "Simplify", "Partial fractions"),
    ).pack(fill="x", pady=8)
    entry = tk.Text(panel, height=4, bg="#1c293b", fg="#e5edf8", insertbackground="white")
    entry.insert("1.0", "x+y+z=6\nx-y=0\ny-z=0")
    entry.pack(fill="x", pady=8)
    variable_row = ttk.Frame(panel)
    variable_row.pack(fill="x", pady=(0, 8))
    ttk.Label(variable_row, text="Variables (comma-separated, for linear systems):").pack(side="left")
    ttk.Entry(variable_row, textvariable=variables, width=14).pack(side="left", padx=8)
    status = tk.StringVar(value="Enter an equation or system.")
    ttk.Label(panel, textvariable=status).pack(anchor="w")
    output = tk.Text(panel, bg="#1c293b", fg="#e5edf8", wrap="word")
    last_snapshot = {}

    def run():
        last_snapshot.clear()
        output.delete("1.0", "end")
        operation = mode.get()
        source = entry.get("1.0", "end-1c").strip()
        try:
            if operation in ("Solve equation", "Polynomial roots"):
                roots, factor, degree = solve_polynomial(source)
                result = f"Degree: {degree}\nFactorization: {factor}\nRoots: {roots}"
                last_snapshot.update(
                    parameters={"operation": operation, "equation": source},
                    results={"degree": int(degree), "factorization": str(factor),
                             "roots": [str(root) for root in roots]},
                )
            elif operation == "Linear system (one equation per line)":
                equations = [line.strip() for line in source.splitlines() if line.strip()]
                selected_variables = tuple(item.strip() for item in variables.get().split(",") if item.strip())
                solution, matrix, vector = solve_linear_system(equations, selected_variables)
                result = (f"Matrix A:\n{sp.pretty(matrix)}\n\nVector b:\n"
                          f"{sp.pretty(vector)}\n\nSolution: {solution}")
                last_snapshot.update(
                    parameters={"operation": operation, "equations": equations, "variables": list(selected_variables)},
                    results={"matrix": str(matrix), "vector": str(vector),
                             "solution": str(solution)},
                )
            else:
                value = calculate(operation, source)
                result = sp.pretty(value) + "\n\n" + str(value)
                last_snapshot.update(parameters={"operation": operation, "expression": source},
                                     results={"result": str(value)})
            output.insert("end", result)
            status.set("Calculation completed.")
        except (ValueError, SyntaxError, ArithmeticError, NotImplementedError) as error:
            status.set("Calculation failed.")
            output.insert("end", f"Error: {error}")

    def show_steps():
        operation = mode.get()
        source = entry.get("1.0", "end-1c").strip()
        try:
            if operation in ("Solve equation", "Polynomial roots"):
                steps = polynomial_solution_steps(source)
            elif operation == "Linear system (one equation per line)":
                equations = [line.strip() for line in source.splitlines() if line.strip()]
                selected_variables = tuple(item.strip() for item in variables.get().split(",") if item.strip())
                steps = linear_system_steps(equations, selected_variables)["steps"]
            else:
                messagebox.showinfo(
                    "Solution steps",
                    "Detailed steps are currently available for polynomial equations and linear systems.",
                    parent=window,
                )
                return
            output.delete("1.0", "end")
            output.insert("end", "STEP-BY-STEP SOLUTION\n\n" + "\n".join(steps))
            status.set("Solution steps generated.")
        except (ValueError, SyntaxError, ArithmeticError, NotImplementedError) as error:
            messagebox.showerror("Solution steps", str(error), parent=window)

    def save_to_project():
        if not last_snapshot:
            messagebox.showinfo("Save to project", "Calculate a result first.", parent=window)
            return
        saved = save_snapshot_dialog(
            window, title=last_snapshot["parameters"]["operation"], module="Algebra Studio",
            parameters=last_snapshot["parameters"], results=last_snapshot["results"],
        )
        if saved:
            status.set(f"Saved calculation #{saved} to project archive.")

    actions = ttk.Frame(panel)
    actions.pack(fill="x", pady=8)
    ttk.Button(actions, text="Calculate", command=run).pack(side="left", fill="x", expand=True)
    ttk.Button(actions, text="Solution steps", command=show_steps).pack(side="left", padx=5)
    ttk.Button(actions, text="Save to project", command=save_to_project).pack(side="left")
    output.pack(fill="both", expand=True)
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_algebra()
