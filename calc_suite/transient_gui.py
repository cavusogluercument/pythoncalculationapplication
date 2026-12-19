"""Interactive time-domain transient analysis for series RC, RL and RLC circuits."""

import tkinter as tk
from tkinter import messagebox, ttk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from .transient_solver import simulate_series_transient


def open_studio():
    window = tk.Tk()
    window.title("Transient Simulation Studio")
    window.geometry("1080x780")
    root = ttk.Frame(window, padding=14)
    root.pack(fill="both", expand=True)
    ttk.Label(root, text="TRANSIENT SIMULATION STUDIO",
              font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(root, text="Series RC · RL · RLC · DC step response · Time-domain waveforms").pack(anchor="w", pady=(2, 10))

    variables = {
        "Resistance (Ω)": tk.StringVar(value="100"),
        "Capacitance (F)": tk.StringVar(value="0.0001"),
        "Inductance (H)": tk.StringVar(value="0.01"),
        "Step voltage (V)": tk.StringVar(value="5"),
        "Stop time (s)": tk.StringVar(value="0.1"),
        "Initial capacitor voltage (V)": tk.StringVar(value="0"),
        "Initial inductor current (A)": tk.StringVar(value="0"),
        "Samples": tk.StringVar(value="1000"),
    }
    topology = tk.StringVar(value="RLC")
    controls = ttk.Frame(root)
    controls.pack(fill="x")
    ttk.Label(controls, text="Topology").grid(row=0, column=0, sticky="w", padx=4, pady=3)
    ttk.Combobox(controls, textvariable=topology, values=("RC", "RL", "RLC"),
                 state="readonly", width=18).grid(row=0, column=1, sticky="ew", padx=4, pady=3)
    for index, (label, variable) in enumerate(variables.items(), start=1):
        row, col = divmod(index, 2)
        ttk.Label(controls, text=label).grid(row=row, column=col * 2, sticky="w", padx=4, pady=3)
        ttk.Entry(controls, textvariable=variable, width=18).grid(row=row, column=col * 2 + 1, sticky="ew", padx=4, pady=3)
    for col in range(4):
        controls.columnconfigure(col, weight=1)

    summary = tk.StringVar(value="Set component values and run the simulation.")
    ttk.Label(root, textvariable=summary).pack(anchor="w", pady=8)
    figure = Figure(figsize=(9, 5), dpi=100)
    voltage_axis = figure.add_subplot(211)
    current_axis = figure.add_subplot(212, sharex=voltage_axis)
    canvas = FigureCanvasTkAgg(figure, master=root)
    canvas.get_tk_widget().pack(fill="both", expand=True)

    def simulate():
        try:
            values = {key: float(variable.get()) for key, variable in variables.items()}
            kind = topology.get()
            result = simulate_series_transient(
                values["Resistance (Ω)"], values["Step voltage (V)"],
                values["Stop time (s)"],
                capacitance=values["Capacitance (F)"] if kind in {"RC", "RLC"} else None,
                inductance=values["Inductance (H)"] if kind in {"RL", "RLC"} else None,
                initial_capacitor_voltage=values["Initial capacitor voltage (V)"],
                initial_inductor_current=values["Initial inductor current (A)"],
                samples=int(values["Samples"]))
            time = result["time_s"]
            voltage_axis.clear()
            current_axis.clear()
            voltage_axis.plot(time, result["source_voltage_v"], label="Source")
            voltage_axis.plot(time, result["resistor_voltage_v"], label="Resistor")
            if kind in {"RC", "RLC"}:
                voltage_axis.plot(time, result["capacitor_voltage_v"], label="Capacitor")
            if kind in {"RL", "RLC"}:
                voltage_axis.plot(time, result["inductor_voltage_v"], label="Inductor")
            voltage_axis.set_ylabel("Voltage (V)")
            voltage_axis.grid(True, alpha=0.25)
            voltage_axis.legend(loc="best", ncols=2)
            current_axis.plot(time, result["current_a"], label="Series current")
            current_axis.set_ylabel("Current (A)")
            current_axis.set_xlabel("Time (s)")
            current_axis.grid(True, alpha=0.25)
            current_axis.legend(loc="best")
            figure.tight_layout()
            canvas.draw_idle()
            summary.set(f"{kind} response · {len(time)} samples · "
                        f"Final current: {result['current_a'][-1]:.5g} A · "
                        f"Final capacitor voltage: {result['capacitor_voltage_v'][-1]:.5g} V")
        except (ValueError, OverflowError) as error:
            messagebox.showerror("Transient simulation input", str(error))

    ttk.Button(root, text="Run transient simulation", command=simulate).pack(fill="x", pady=(8, 0))
    simulate()
    window.mainloop()


if __name__ == "__main__":
    open_studio()
