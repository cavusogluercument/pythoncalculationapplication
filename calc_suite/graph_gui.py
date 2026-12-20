"""Interactive two-dimensional graphing workspace."""

import csv
from .ui_theme import create_window
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from .graphing import intersections, sample
from .project_integration import save_snapshot_dialog


def open_graph(parent=None):
    window = create_window(parent)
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
    options = ttk.Frame(panel)
    options.pack(fill="x")
    shade = tk.BooleanVar(value=False)
    mark_crossings = tk.BooleanVar(value=True)
    ttk.Checkbutton(options, text="Shade signed area", variable=shade).pack(side="left")
    ttk.Checkbutton(options, text="Mark intersections", variable=mark_crossings).pack(side="left", padx=12)
    status = tk.StringVar()
    ttk.Label(panel, textvariable=status).pack(anchor="w")
    figure = Figure(figsize=(7, 4), dpi=100)
    axes = figure.add_subplot(111)
    canvas = FigureCanvasTkAgg(figure, master=panel)
    NavigationToolbar2Tk(canvas, panel).update()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    curves = []
    last_snapshot = {}

    def draw():
        nonlocal curves
        try:
            expression, lower, upper = [field.get() for field in fields]
            expressions = [item.strip() for item in expression.split(";") if item.strip()]
            if not 1 <= len(expressions) <= 8:
                raise ValueError("Enter one to eight functions separated by semicolons.")
            curves = [(item, *sample(item, float(lower), float(upper))) for item in expressions]
            last_snapshot["parameters"] = {"expressions": expressions, "min_x": float(lower), "max_x": float(upper), "shade_signed_area": bool(shade.get()), "mark_intersections": bool(mark_crossings.get())}
            last_snapshot["results"] = {"curves": [{"expression": item, "x": np.asarray(x).tolist(), "y": np.asarray(y).tolist()} for item, x, y in curves]}
            axes.clear()
            for item, x, y in curves:
                axes.plot(x, y, label=item)
                if shade.get():
                    axes.fill_between(x, 0, y, where=np.isfinite(y), alpha=0.15)
            crossing_count = 0
            if mark_crossings.get():
                for index, (_, x, first_y) in enumerate(curves):
                    for _, _, second_y in curves[index + 1:]:
                        points = intersections(x, first_y, second_y)
                        if points:
                            axes.scatter(*zip(*points), s=28, zorder=5)
                            crossing_count += len(points)
            axes.axhline(0, color="gray", linewidth=0.7)
            axes.axvline(0, color="gray", linewidth=0.7)
            axes.grid(alpha=0.25)
            axes.legend()
            axes.set_xlabel("x")
            axes.set_ylabel("f(x)")
            figure.tight_layout()
            canvas.draw()
            status.set(f"Ready — {crossing_count} estimated intersection(s). Toolbar supports zoom, pan and PNG.")
        except (ValueError, SyntaxError, ArithmeticError, TypeError) as error:
            status.set(f"Error: {error}")

    ttk.Button(controls, text="Plot", command=draw).pack(side="left")

    def export_data():
        if not curves:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.writer(stream)
                writer.writerow(["x", *[curve[0] for curve in curves]])
                for row in range(len(curves[0][1])):
                    writer.writerow([curves[0][1][row], *[curve[2][row] for curve in curves]])
        except OSError as error:
            messagebox.showerror("CSV export failed", str(error))

    def save_to_project():
        if not last_snapshot:
            messagebox.showinfo("Save to project", "Plot at least one function first.", parent=window)
            return
        saved = save_snapshot_dialog(window, title="Function graph: " + "; ".join(last_snapshot["parameters"]["expressions"]),
            module="Graphing Studio", parameters=last_snapshot["parameters"],
            results=last_snapshot["results"])
        if saved:
            status.set("Saved graph snapshot #" + str(saved) + " to project archive.")

    ttk.Button(controls, text="Save to project", command=save_to_project).pack(side="left", padx=5)
    ttk.Button(controls, text="Export CSV", command=export_data).pack(side="left", padx=5)
    draw()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_graph()
