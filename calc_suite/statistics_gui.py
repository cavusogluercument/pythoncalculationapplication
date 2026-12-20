"""Statistics workspace with histogram and regression plots."""

import tkinter as tk
from tkinter import ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from .statistics import anova, compare, data, describe, mean_interval, normality, regression
from .ui_theme import create_window


def open_statistics(parent=None):
    window = create_window(parent)
    window.title("Statistics Studio")
    window.geometry("850x700")
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="STATISTICS STUDIO", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    mode = tk.StringVar(value="Descriptive statistics")
    ttk.Combobox(panel, textvariable=mode, state="readonly",
                 values=("Descriptive statistics", "Linear regression", "Pearson correlation", "Spearman correlation", "Welch t-test", "Paired t-test", "Shapiro-Wilk", "95% mean interval", "Two-group ANOVA")).pack(fill="x")
    fields = []
    for label, value in (("X / observations (comma separated)", "1,2,3,4,5"),
                         ("Y / second sample", "2,4,6,8,10")):
        ttk.Label(panel, text=label).pack(anchor="w")
        entry = ttk.Entry(panel)
        entry.insert(0, value)
        entry.pack(fill="x")
        fields.append(entry)
    output = tk.Text(panel, height=6, wrap="word")
    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)
    canvas = FigureCanvasTkAgg(fig, master=panel)

    def run():
        output.delete("1.0", "end")
        try:
            x = data([float(v) for v in fields[0].get().split(",")])
            ax.clear()
            if mode.get() == "Linear regression":
                y = data([float(v) for v in fields[1].get().split(",")])
                result = regression(x, y)
                line = np.linspace(x.min(), x.max(), 100)
                ax.scatter(x, y)
                ax.plot(line, result["slope"]*line+result["intercept"])
            elif mode.get() in ("Shapiro-Wilk", "95% mean interval"):
                result = normality(x) if mode.get() == "Shapiro-Wilk" else mean_interval(x)
                ax.hist(x, bins="auto", edgecolor="white")
            elif mode.get() == "Two-group ANOVA":
                y = data([float(v) for v in fields[1].get().split(",")])
                result = anova([x, y])
                ax.boxplot([x, y])
            elif mode.get() != "Descriptive statistics":
                y = data([float(v) for v in fields[1].get().split(",")])
                result = compare(x, y, mode.get())
                if "correlation" in mode.get():
                    ax.scatter(x, y)
                else:
                    ax.boxplot([x, y])
                    ax.set_xticks([1, 2], ["X", "Y"])
            else:
                result = describe(x)
                ax.hist(x, bins="auto", edgecolor="white")
            output.insert("end", "\n".join(f"{key}: {value:.6g}" for key, value in result.items()))
            ax.grid(alpha=0.2)
            fig.tight_layout()
            canvas.draw()
        except (ValueError, ArithmeticError) as error:
            output.insert("end", str(error))

    ttk.Button(panel, text="Analyze", command=run).pack(fill="x")
    output.pack(fill="x")
    NavigationToolbar2Tk(canvas, panel).update()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    run()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_statistics()
