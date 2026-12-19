"""Interactive two-dimensional graphing workspace."""

import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

import numpy as np

from .graphing import sample


def open_graph(parent=None):
    window = tk.Toplevel(parent) if parent else tk.Tk()
    window.title("Graphing Studio")
    window.geometry("900x680")
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="GRAPHING STUDIO", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    controls = ttk.Frame(panel)
    controls.pack(fill="x", pady=8)
    fields = []
    for label, initial, width in (("f(x); g(x)", "sin(x); cos(x)", 25), ("Min x", "-10", 8), ("Max x", "10", 8)):
        ttk.Label(controls, text=label).pack(side="left")
        entry = ttk.Entry(controls, width=width)
        entry.insert(0, initial)
        entry.pack(side="left", padx=5)
        fields.append(entry)
    shade = tk.BooleanVar(value=False)
    ttk.Checkbutton(panel, text="Shade signed area over visible interval", variable=shade).pack(anchor="w")
    status = tk.StringVar()
    ttk.Label(panel, textvariable=status).pack(anchor="w")
    figure = Figure(figsize=(7, 4), dpi=100)
    axes = figure.add_subplot(111)
    canvas = FigureCanvasTkAgg(figure, master=panel)
    NavigationToolbar2Tk(canvas, panel).update()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    def draw():
        try:
            expression, lower, upper = [field.get() for field in fields]
            expressions = [item.strip() for item in expression.split(";") if item.strip()]
            if not 1 <= len(expressions) <= 8:
                raise ValueError("Enter one to eight functions separated by semicolons.")
            curves = [(item, *sample(item, float(lower), float(upper))) for item in expressions]
            axes.clear()
            for item, x, y in curves:
                axes.plot(x, y, label=item)
                if shade.get():
                    axes.fill_between(x, 0, y, where=np.isfinite(y), alpha=0.15)
            axes.axhline(0, color="gray", linewidth=0.7)
            axes.axvline(0, color="gray", linewidth=0.7)
            axes.grid(alpha=0.25)
            axes.legend()
            axes.set_xlabel("x")
            axes.set_ylabel("f(x)")
            figure.tight_layout()
            canvas.draw()
            status.set("Ready — use the toolbar to zoom, pan or save PNG.")
        except (ValueError, SyntaxError, ArithmeticError, TypeError) as error:
            status.set(f"Error: {error}")

    ttk.Button(controls, text="Plot", command=draw).pack(side="left")
    draw()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_graph()
