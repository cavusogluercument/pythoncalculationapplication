"""Desktop workspace for symbolic calculus."""

import tkinter as tk
from tkinter import messagebox, ttk

import sympy as sp

from .calculus import X, derivative, integral, integral_explanation, limit, parse, taylor
from .formula_tools import calculation_steps, derivative_steps, to_latex
from .project_integration import save_snapshot_dialog
from .ui_theme import create_window


def open_calculus(parent=None):
    window = create_window(parent)
    window.title("Calculus Studio")
    window.geometry("820x640")
    panel = ttk.Frame(window, padding=20)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="CALCULUS STUDIO", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    mode = tk.StringVar(value="Indefinite integral")
    ttk.Combobox(panel, textvariable=mode, state="readonly", values=(
        "Indefinite integral", "Definite integral", "Derivative", "Limit", "Taylor polynomial"
    )).pack(fill="x", pady=8)
    expression = ttk.Entry(panel)
    expression.pack(fill="x", pady=8)
    expression.insert(0, "x^2+2*x")
    keys = ttk.Frame(panel)
    keys.pack(fill="x")
    for col in range(7):
        keys.columnconfigure(col, weight=1, uniform="key")
    for i, token in enumerate(("x", "^", "+", "-", "*", "/", "sin(", "cos(", "sqrt(", "log(", "exp(", "pi", "(", ")")):
        ttk.Button(keys, text=token, width=4, command=lambda t=token: expression.insert(tk.INSERT, t)).grid(row=i//7, column=i%7, sticky="ew", padx=1, pady=1)
    bounds = ttk.Frame(panel)
    bounds.pack(fill="x", pady=8)
    ttk.Label(bounds, text="Lower bound / limit point / center").pack(side="left")
    lower = ttk.Entry(bounds, width=10)
    lower.pack(side="left", padx=5)
    lower.insert(0, "0")
    ttk.Label(bounds, text="Upper bound / Taylor degree").pack(side="left")
    upper = ttk.Entry(bounds, width=10)
    upper.pack(side="left", padx=5)
    upper.insert(0, "2")
    output = tk.Text(panel, bg="#1c293b", fg="#e5edf8", wrap="word")

    def copy_latex():
        try:
            latex = to_latex(expression.get())
            window.clipboard_clear()
            window.clipboard_append(latex)
            status.set("LaTeX copied to clipboard.")
        except (ValueError, SyntaxError) as error:
            messagebox.showerror("Formula error", str(error))

    def show_derivative_steps():
        try:
            steps = derivative_steps(expression.get())
            output.delete("1.0", "end")
            output.insert("end", "Derivative steps (common rules):\n\n" + "\n".join(steps))
        except (ValueError, SyntaxError) as error:
            messagebox.showerror("Formula error", str(error))

    status = tk.StringVar(value="Enter an expression and choose an operation.")
    ttk.Label(panel, textvariable=status).pack(anchor="w")

    def calculate():
        output.delete("1.0", "end")
        try:
            source = expression.get()
            operation = mode.get()
            expr = parse(source)
            if operation == "Derivative":
                result = derivative(source)
            elif operation == "Taylor polynomial":
                result = taylor(source, lower.get(), int(upper.get()))
            elif operation == "Limit":
                result = limit(source, lower.get())
            elif operation == "Definite integral":
                result = integral(source, lower.get(), upper.get())
            else:
                result = integral(source)
            output.insert("end", "Input: " + str(expr) + "\n\n")
            output.insert("end", "Result:\n" + sp.pretty(result))
            if operation in ("Indefinite integral", "Definite integral"):
                output.insert("end", "\n\nIntegration rules:\n" + "\n".join(integral_explanation(source)))
            if operation == "Indefinite integral" and not result.has(sp.Integral):
                output.insert("end", "\n\nAntiderivative: " + str(result) + " + C\n\n")
                check = sp.simplify(sp.diff(result, X) - expr)
                output.insert("end", "Derivative check: " + ("Verified" if check == 0 else str(check)))
            elif operation == "Definite integral" and result.is_number:
                output.insert("end", "\n\nApproximation: " + str(result.evalf(12)))
        except (ValueError, SyntaxError, ArithmeticError, NotImplementedError) as error:
            output.insert("end", f"Error: {error}")

    actions = ttk.Frame(panel)
    actions.pack(fill="x", pady=8)
    ttk.Button(actions, text="Calculate", command=calculate).pack(side="left", fill="x", expand=True)
    ttk.Button(actions, text="Copy LaTeX", command=copy_latex).pack(side="left", padx=5)
    ttk.Button(actions, text="Derivative steps", command=show_derivative_steps).pack(side="left")


    def show_solution_steps():
        try:
            steps = calculation_steps(expression.get(), mode.get(), lower.get(), upper.get())
            output.delete("1.0", "end")
            output.insert("end", "STEP-BY-STEP SOLUTION\n\n" + "\n".join(steps))
            status.set("Solution outline generated. Verify each step against the result.")
        except (ValueError, SyntaxError, ArithmeticError, NotImplementedError) as error:
            messagebox.showerror("Solution steps", str(error), parent=window)

    def save_to_project():
        result_text = output.get("1.0", "end").strip()
        if not result_text:
            messagebox.showinfo("Save to project", "Calculate a result first.", parent=window)
            return
        calculation_id = save_snapshot_dialog(
            window, title=mode.get() + ": " + expression.get(),
            module="Calculus Studio",
            parameters={"expression": expression.get(), "operation": mode.get(),
                        "lower": lower.get(), "upper_or_degree": upper.get()},
            results={"display": result_text})
        if calculation_id:
            status.set("Saved calculation #" + str(calculation_id) + " to project archive.")

    ttk.Button(actions, text="Solution steps", command=show_solution_steps).pack(side="left", padx=5)
    ttk.Button(actions, text="Save to project", command=save_to_project).pack(side="left", padx=5)
    output.pack(fill="both", expand=True)
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_calculus()
