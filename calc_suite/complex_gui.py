"""Complex Numbers Studio desktop workspace."""

import tkinter as tk
from tkinter import messagebox, ttk

from .complex_numbers import calculate, de_moivre, nth_roots, polar_form
from .project_integration import save_snapshot_dialog
from .ui_theme import create_window


def open_complex_numbers(parent=None):
    window = create_window(parent)
    window.title("Complex Numbers Studio")
    window.geometry("850x650")
    panel = ttk.Frame(window, padding=18)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="COMPLEX NUMBERS STUDIO",
              font=("Segoe UI", 19, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Arithmetic • Polar form • Euler / De Moivre • Roots • Phasors").pack(anchor="w", pady=(2, 12))

    fields = {}
    row = ttk.Frame(panel)
    row.pack(fill="x")
    for key, label, default in (
        ("real_a", "Real A", "3"), ("imag_a", "Imag A", "4"),
        ("real_b", "Real B", "1"), ("imag_b", "Imag B", "2"),
        ("power", "Power n", "3"), ("degree", "Root degree", "3"),
    ):
        box = ttk.Frame(row)
        box.pack(side="left", padx=(0, 8))
        ttk.Label(box, text=label).pack(anchor="w")
        variable = tk.StringVar(value=default)
        ttk.Entry(box, textvariable=variable, width=10).pack()
        fields[key] = variable

    operation = tk.StringVar(value="add")
    ttk.Label(panel, text="Arithmetic operation").pack(anchor="w", pady=(10, 2))
    ttk.Combobox(panel, textvariable=operation, state="readonly",
                 values=("add", "subtract", "multiply", "divide"), width=18).pack(anchor="w")
    output = tk.Text(panel, height=17, bg="#1c293b", fg="#e5edf8",
                     insertbackground="white", wrap="word")
    output.pack(fill="both", expand=True, pady=12)
    status = tk.StringVar(value="Enter real and imaginary parts.")
    ttk.Label(panel, textvariable=status).pack(anchor="w")
    last = {}

    def run():
        try:
            a = complex(float(fields["real_a"].get()), float(fields["imag_a"].get()))
            b = complex(float(fields["real_b"].get()), float(fields["imag_b"].get()))
            result = calculate(a.real, a.imag, b.real, b.imag, operation.get())
            polar = polar_form(a.real, a.imag)
            roots = nth_roots(a.real, a.imag, int(fields["degree"].get()))
            powered = de_moivre(polar["magnitude"], polar["angle_deg"], int(fields["power"].get()))
            lines = [
                f"A = {a}", f"B = {b}", f"A {operation.get()} B = {result}",
                "", "POLAR FORM OF A",
                f"|A| = {polar['magnitude']:.10g}",
                f"arg(A) = {polar['angle_deg']:.10g}° ({polar['angle_rad']:.10g} rad)",
                f"A = {polar['magnitude']:.8g} ∠ {polar['angle_deg']:.8g}°",
                "", f"DE MOIVRE: A^{fields['power'].get()} = {powered}",
                "", f"{fields['degree'].get()}-TH ROOTS OF A",
            ]
            lines.extend(f"z{index + 1} = {root.real:.8g} {'+' if root.imag >= 0 else '-'} {abs(root.imag):.8g}j"
                         for index, root in enumerate(roots))
            output.delete("1.0", "end")
            output.insert("end", "\n".join(lines))
            last.clear()
            last.update(
                parameters={key: variable.get() for key, variable in fields.items()} | {"operation": operation.get()},
                results={"arithmetic_result": [result.real, result.imag],
                         "polar": polar, "de_moivre": [powered.real, powered.imag],
                         "roots": [[root.real, root.imag] for root in roots]},
            )
            status.set("Complex-number analysis completed.")
        except (ValueError, TypeError, ArithmeticError) as error:
            status.set("Calculation failed.")
            messagebox.showerror("Complex Numbers Studio", str(error), parent=window)

    def save_to_project():
        if not last:
            messagebox.showinfo("Save to project", "Calculate first.", parent=window)
            return
        saved = save_snapshot_dialog(window, title="Complex-number analysis",
            module="Complex Numbers Studio", parameters=last["parameters"], results=last["results"])
        if saved:
            status.set(f"Saved calculation #{saved} to project archive.")

    actions = ttk.Frame(panel)
    actions.pack(fill="x")
    ttk.Button(actions, text="Calculate", command=run).pack(side="left")
    ttk.Button(actions, text="Save to project", command=save_to_project).pack(side="left", padx=6)
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_complex_numbers()
