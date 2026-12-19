"""Control systems frequency response workspace."""

import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from .control import analyze, step_response


def open_control(parent=None):
    window = tk.Toplevel(parent) if parent else tk.Tk()
    window.title("Control Systems Studio")
    window.geometry("900x740")
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="CONTROL SYSTEMS STUDIO", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    fields = []
    for label, initial in (("Numerator coefficients", "1"), ("Denominator coefficients", "0.01, 1"),
                           ("Minimum frequency (Hz)", "0.1"), ("Maximum frequency (Hz)", "10000"), ("Step duration (s)", "1")):
        row = ttk.Frame(panel)
        row.pack(fill="x")
        ttk.Label(row, text=label, width=30).pack(side="left")
        entry = ttk.Entry(row)
        entry.insert(0, initial)
        entry.pack(side="left", fill="x", expand=True)
        fields.append(entry)
    status = tk.StringVar()
    figure = Figure(figsize=(7, 5), dpi=100)
    magnitude, phase, step_axis = figure.subplots(3, 1)
    canvas = FigureCanvasTkAgg(figure, master=panel)

    def draw():
        try:
            num, den = [[float(v) for v in field.get().split(",")] for field in fields[:2]]
            result = analyze(num, den, float(fields[2].get()), float(fields[3].get()))
            for axis, key, label in ((magnitude, "magnitude_db", "Magnitude (dB)"),
                                     (phase, "phase_deg", "Phase (deg)")):
                axis.clear()
                axis.semilogx(result["frequency"], result[key])
                axis.set_ylabel(label)
                axis.grid(True, which="both", alpha=0.25)
            phase.set_xlabel("Frequency (Hz)")
            step_axis.clear()
            time, response = step_response(num, den, float(fields[4].get()))
            step_axis.plot(time, response)
            step_axis.set_xlabel("Time (s)")
            step_axis.set_ylabel("Step response")
            step_axis.grid(alpha=0.25)
            figure.tight_layout()
            canvas.draw()
            status.set("Strictly stable denominator: " + str(result["stable"]) + " | Poles: " + str(result["poles"]))
        except (ValueError, ArithmeticError) as error:
            status.set(str(error))

    ttk.Button(panel, text="Analyze", command=draw).pack(fill="x", pady=6)
    ttk.Label(panel, textvariable=status, wraplength=800).pack(fill="x")
    NavigationToolbar2Tk(canvas, panel).update()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    draw()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_control()
