"""Control systems frequency response workspace."""

from .ui_theme import create_window
import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from .project_integration import save_snapshot_dialog

from .control import (
    analyze,
    impulse_response,
    nyquist,
    pid_closed_loop,
    root_locus,
    step_metrics,
    step_response,
)


def open_control(parent=None):
    window = create_window(parent)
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
    last_snapshot = {}
    figure = Figure(figsize=(7, 5), dpi=100)
    magnitude, phase, step_axis = figure.subplots(3, 1)
    canvas = FigureCanvasTkAgg(figure, master=panel)

    def draw():
        try:
            num, den = [[float(v) for v in field.get().split(",")] for field in fields[:2]]
            result = analyze(num, den, float(fields[2].get()), float(fields[3].get()))
            time, response = step_response(num, den, float(fields[4].get()))
            last_snapshot["parameters"] = {"numerator": num, "denominator": den, "min_frequency_hz": fields[2].get(), "max_frequency_hz": fields[3].get(), "step_duration_s": fields[4].get()}
            last_snapshot["results"] = {"stable": bool(result["stable"]), "poles": np.asarray(result["poles"]).tolist(), "frequency": np.asarray(result["frequency"]).tolist(), "magnitude_db": np.asarray(result["magnitude_db"]).tolist(), "phase_deg": np.asarray(result["phase_deg"]).tolist(), "step_time": np.asarray(time).tolist(), "step_response": np.asarray(response).tolist()}
            for axis, key, label in ((magnitude, "magnitude_db", "Magnitude (dB)"),
                                     (phase, "phase_deg", "Phase (deg)")):
                axis.clear()
                axis.semilogx(result["frequency"], result[key])
                axis.set_ylabel(label)
                axis.grid(True, which="both", alpha=0.25)
            phase.set_xlabel("Frequency (Hz)")
            step_axis.clear()
            step_axis.plot(time, response)
            step_axis.set_xlabel("Time (s)")
            step_axis.set_ylabel("Step response")
            step_axis.grid(alpha=0.25)
            figure.tight_layout()
            canvas.draw()
            summary = "Strictly stable denominator: " + str(result["stable"]) + " | Poles: " + str(result["poles"])
            if result["stable"] and den[-1] != 0 and num[-1] != 0:
                metrics = step_metrics(time, response, num[-1] / den[-1])
                summary += " | Sampled metrics: " + str(metrics)
            status.set(summary)
        except (ValueError, ArithmeticError) as error:
            status.set(str(error))

    def extra_plots():
        try:
            num, den = [[float(v) for v in field.get().split(",")] for field in fields[:2]]
            response = nyquist(num, den, float(fields[2].get()), float(fields[3].get()))
            popup = tk.Toplevel(window)
            popup.title("Nyquist and impulse analysis")
            extra = Figure(figsize=(8, 6), dpi=100)
            a, b = extra.subplots(2, 1)
            a.plot(response.real, response.imag)
            a.plot(response.real, -response.imag, linestyle="--")
            a.plot(-1, 0, "rx")
            a.set_title("Sampled Nyquist response")
            a.set_xlabel("Real")
            a.set_ylabel("Imaginary")
            a.grid(True)
            try:
                t, y = impulse_response(num, den, float(fields[4].get()))
                b.plot(t, y)
                b.set_title("Impulse response")
                b.set_xlabel("Time (s)")
            except ValueError as error:
                b.set_title(str(error))
            extra.tight_layout()
            plot = FigureCanvasTkAgg(extra, master=popup)
            NavigationToolbar2Tk(plot, popup).update()
            plot.get_tk_widget().pack(fill="both", expand=True)
            plot.draw()
        except (ValueError, ArithmeticError) as error:
            status.set(str(error))

    def controller():
        popup = tk.Toplevel(window)
        popup.title("PID and Root Locus")
        inputs = []
        for label, value in (("Kp", "1"), ("Ki", "0"), ("Kd", "0"), ("Maximum locus gain", "100")):
            ttk.Label(popup, text=label).pack()
            field = ttk.Entry(popup)
            field.insert(0, value)
            field.pack()
            inputs.append(field)
        info = tk.StringVar()
        ttk.Label(popup, textvariable=info, wraplength=650).pack()
        fig = Figure(figsize=(7, 5), dpi=100)
        a, b = fig.subplots(2, 1)
        plot = FigureCanvasTkAgg(fig, master=popup)

        def simulate():
            try:
                num, den = [[float(v) for v in field.get().split(",")] for field in fields[:2]]
                kp, ki, kd, maximum = [float(field.get()) for field in inputs]
                cn, cd = pid_closed_loop(num, den, kp, ki, kd)
                t, y = step_response(cn, cd, float(fields[4].get()))
                roots = root_locus(num, den, np.linspace(0, maximum, 300))
                a.clear()
                b.clear()
                a.plot(t, y)
                a.set_title("Closed-loop PID step response")
                for poles in roots:
                    b.scatter(poles.real, poles.imag, s=2, color="teal")
                b.axvline(0, color="gray")
                b.set_title("Plant root locus (proportional gain)")
                b.set_xlabel("Real")
                b.set_ylabel("Imaginary")
                info.set("Closed-loop denominator stable: " + str(analyze(cn, cd)["stable"]))
                fig.tight_layout()
                plot.draw()
            except (ValueError, ArithmeticError) as error:
                info.set(str(error))

        ttk.Button(popup, text="Simulate", command=simulate).pack()
        plot.get_tk_widget().pack(fill="both", expand=True)
        simulate()

    def save_to_project():
        if not last_snapshot:
            messagebox.showinfo("Save to project", "Run the control analysis first.", parent=window)
            return
        saved = save_snapshot_dialog(window, title="Control system frequency and step response",
            module="Control Systems Studio", parameters=last_snapshot["parameters"],
            results=last_snapshot["results"])
        if saved:
            status.set("Saved calculation #" + str(saved) + " to project archive.")

    ttk.Button(panel, text="Save to project", command=save_to_project).pack(fill="x")
    ttk.Button(panel, text="PID / Root Locus", command=controller).pack(fill="x")
    ttk.Button(panel, text="Analyze", command=draw).pack(fill="x", pady=6)
    ttk.Button(panel, text="Nyquist / Impulse", command=extra_plots).pack(fill="x")
    ttk.Label(panel, textvariable=status, wraplength=800).pack(fill="x")
    NavigationToolbar2Tk(canvas, panel).update()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    draw()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_control()
