"""Interactive definite-integral graph and Riemann-sum workspace."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from .integral_visualizer import integral_profile
from .project_integration import save_snapshot_dialog
from .ui_theme import create_window


def open_integral_visualizer(parent=None):
    window = create_window(parent)
    window.title("Integral Visualizer")
    window.geometry("1100x760")
    window.minsize(850, 620)
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="INTEGRAL VISUALIZER",
              font=("Segoe UI", 19, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Explore signed area, exact integration and Riemann-sum convergence.",
              foreground="#64748b").pack(anchor="w", pady=(2, 12))

    controls = ttk.Frame(panel)
    controls.pack(fill="x")
    variables = {
        "expression": tk.StringVar(value="x^2"),
        "lower": tk.StringVar(value="0"),
        "upper": tk.StringVar(value="3"),
        "rectangles": tk.StringVar(value="12"),
        "method": tk.StringVar(value="midpoint"),
    }
    for label, key, width in (
        ("f(x)", "expression", 20), ("Lower", "lower", 8),
        ("Upper", "upper", 8), ("Rectangles", "rectangles", 8),
    ):
        group = ttk.Frame(controls)
        group.pack(side="left", padx=(0, 8))
        ttk.Label(group, text=label).pack(anchor="w")
        ttk.Entry(group, textvariable=variables[key], width=width).pack()
    method_box = ttk.Frame(controls)
    method_box.pack(side="left", padx=(0, 8))
    ttk.Label(method_box, text="Riemann method").pack(anchor="w")
    ttk.Combobox(method_box, textvariable=variables["method"],
                 values=("left", "right", "midpoint"), state="readonly",
                 width=11).pack()

    figure = Figure(figsize=(8, 4.6), dpi=100, constrained_layout=True)
    axis = figure.add_subplot(111)
    axis.set_xlabel("x")
    axis.set_ylabel("f(x)")
    axis.grid(True, alpha=0.25)
    canvas = FigureCanvasTkAgg(figure, master=panel)
    canvas.get_tk_widget().pack(fill="both", expand=True, pady=10)
    summary = tk.StringVar(value="Enter a function and bounds, then select Plot & calculate.")
    ttk.Label(panel, textvariable=summary, wraplength=1000).pack(anchor="w", before=canvas.get_tk_widget())
    last_profile = {}

    def calculate():
        try:
            profile = integral_profile(
                variables["expression"].get(), float(variables["lower"].get()),
                float(variables["upper"].get()), rectangles=int(variables["rectangles"].get()),
                method=variables["method"].get())
        except (ValueError, TypeError, ArithmeticError, SyntaxError) as error:
            messagebox.showerror("Integral Visualizer", str(error), parent=window)
            return
        last_profile.clear()
        last_profile.update(profile)
        axis.clear()
        axis.plot(profile["x"], profile["y"], label=f"f(x) = {profile['expression']}", linewidth=2)
        axis.axhline(0, color="#64748b", linewidth=0.8)
        axis.fill_between(profile["x"], profile["y"], 0, where=np.isfinite(profile["y"]),
                          alpha=0.18, interpolate=True, label="Signed area")
        edges = profile["edges"]
        heights = profile["heights"]
        for index, height in enumerate(heights):
            left = edges[index]
            width = profile["rectangle_width"]
            axis.bar(left, height, width=width, align="edge", alpha=0.22,
                     edgecolor="#0f766e", linewidth=0.7)
        axis.set_xlim(profile["lower"], profile["upper"])
        axis.set_xlabel("x")
        axis.set_ylabel("f(x)")
        axis.set_title(f"Riemann sum ({profile['riemann_method']})")
        axis.grid(True, alpha=0.25)
        axis.legend(loc="best")
        canvas.draw_idle()
        exact = profile["symbolic_result"]
        approximation = profile["riemann_sum"]
        error = profile["absolute_error"]
        summary.set(
            f"Exact integral: {exact}   |   Riemann sum: {approximation:.10g}"
            + (f"   |   Absolute error: {error:.4g}" if error is not None else "")
        )

    def export_figure(extension):
        if not last_profile:
            messagebox.showinfo("Export", "Plot the integral first.", parent=window)
            return
        path = filedialog.asksaveasfilename(
            parent=window, defaultextension="." + extension,
            filetypes=[(extension.upper(), "*." + extension)],
            initialfile="integral_visualization." + extension)
        if not path:
            return
        try:
            figure.savefig(path, dpi=240, bbox_inches="tight")
            summary.set(f"Graph exported: {path}")
        except OSError as error:
            messagebox.showerror("Export", str(error), parent=window)

    def save_to_project():
        if not last_profile:
            messagebox.showinfo("Save to project", "Calculate the integral first.", parent=window)
            return
        saved = save_snapshot_dialog(
            window, title=f"Integral visualization: {last_profile['expression']}",
            module="Integral Visualizer",
            parameters={key: variables[key].get() for key in variables},
            results={
                "symbolic_result": last_profile["symbolic_result"],
                "riemann_sum": last_profile["riemann_sum"],
                "absolute_error": last_profile["absolute_error"],
                "sample_count": len(last_profile["x"]),
                "curve_x": last_profile["x"].tolist(),
                "curve_y": last_profile["y"].tolist(),
            })
        if saved:
            summary.set(f"Saved integral snapshot #{saved} to project archive.")

    actions = ttk.Frame(panel)
    actions.pack(fill="x", before=canvas.get_tk_widget())
    ttk.Button(actions, text="Plot & calculate", command=calculate).pack(side="left")
    ttk.Button(actions, text="Export PNG", command=lambda: export_figure("png")).pack(side="left", padx=5)
    ttk.Button(actions, text="Export PDF", command=lambda: export_figure("pdf")).pack(side="left")
    ttk.Button(actions, text="Save to project", command=save_to_project).pack(side="left", padx=5)
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_integral_visualizer()
