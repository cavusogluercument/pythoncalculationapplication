"""Interactive time-domain transient analysis for series RC, RL and RLC circuits."""

import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from .engineering_report import generate_transient_report
from .project_integration import save_snapshot_dialog
from .report_exports import export_transient_pdf, export_transient_xlsx
from .transient_solver import simulate_series_transient
from .ui_theme import create_window


def open_studio(parent=None):
    window = create_window(parent)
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
    source_type = tk.StringVar(value="step")
    frequency = tk.StringVar(value="50")
    amplitude = tk.StringVar(value="5")
    offset = tk.StringVar(value="0")
    controls = ttk.Frame(root)
    controls.pack(fill="x")
    ttk.Label(controls, text="Topology").grid(row=0, column=0, sticky="w", padx=4, pady=3)
    ttk.Label(controls, text="Source").grid(row=0, column=2, sticky="w", padx=4, pady=3)
    ttk.Combobox(controls, textvariable=source_type, values=("step", "sine", "square"),
                 state="readonly", width=12).grid(row=0, column=3, sticky="ew", padx=4, pady=3)
    ttk.Combobox(controls, textvariable=topology, values=("RC", "RL", "RLC"),
                 state="readonly", width=18).grid(row=0, column=1, sticky="ew", padx=4, pady=3)
    variables.update({
        "Source frequency (Hz)": frequency,
        "Source amplitude (V)": amplitude,
        "Source offset (V)": offset,
    })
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
                samples=int(values["Samples"]),
                source_type=source_type.get(),
                frequency_hz=values["Source frequency (Hz)"],
                source_amplitude=values["Source amplitude (V)"],
                source_offset=values["Source offset (V)"])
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
            window.last_result = result
            window.last_parameters = values.copy()
            window.last_parameters['Topology'] = kind
            window.last_parameters['Source type'] = source_type.get()
            summary.set(f"{kind} response · {len(time)} samples · "
                        f"Final current: {result['current_a'][-1]:.5g} A · "
                        f"Final capacitor voltage: {result['capacitor_voltage_v'][-1]:.5g} V")
        except (ValueError, OverflowError) as error:
            messagebox.showerror("Transient simulation input", str(error))

    toolbar = NavigationToolbar2Tk(canvas, root, pack_toolbar=False)
    toolbar.update()
    toolbar.pack(fill="x", before=canvas.get_tk_widget())
    cursor_readout = tk.StringVar(value="Click a waveform to inspect its nearest sample.")
    ttk.Label(root, textvariable=cursor_readout).pack(anchor="w", pady=3, before=canvas.get_tk_widget())

    def inspect_point(event):
        if event.inaxes is None or event.xdata is None:
            return
        result = getattr(window, "last_result", None)
        if result is None:
            return
        index = int(abs(result["time_s"] - event.xdata).argmin())
        cursor_readout.set(
            f"t={result['time_s'][index]:.6g} s | "
            f"Vs={result['source_voltage_v'][index]:.6g} V | "
            f"Vr={result['resistor_voltage_v'][index]:.6g} V | "
            f"Vc={result['capacitor_voltage_v'][index]:.6g} V | "
            f"i={result['current_a'][index]:.6g} A")

    canvas.mpl_connect("button_press_event", inspect_point)

    def export_csv():
        result = getattr(window, "last_result", None)
        if result is None:
            messagebox.showinfo("Export", "Run a simulation first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                             filetypes=[("CSV", "*.csv")])
        if not path:
            return
        keys = ("time_s", "source_voltage_v", "resistor_voltage_v",
                "capacitor_voltage_v", "inductor_voltage_v", "current_a")
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(keys)
            writer.writerows(zip(*(result[key] for key in keys)))
        summary.set(f"Waveform data exported: {path}")

    def export_report():
        result = getattr(window, "last_result", None)
        if result is None:
            messagebox.showinfo("Report", "Run a simulation first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".html",
                                             filetypes=[("HTML report", "*.html")])
        if not path:
            return
        try:
            generated = generate_transient_report(
                result, path, parameters=getattr(window, "last_parameters", {}))
            summary.set(f"Report created: {generated['html_path']} | Plot: {generated['plot_path']}")
            messagebox.showinfo("Report generated",
                                f"HTML report and waveform image saved.\n{generated['html_path']}")
        except (ValueError, OSError) as error:
            messagebox.showerror("Report generation", str(error))

    def export_pdf():
        result = getattr(window, "last_result", None)
        if result is None:
            messagebox.showinfo("PDF export", "Run a simulation first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf",
                                             filetypes=[("PDF report", "*.pdf")])
        if not path:
            return
        try:
            export_transient_pdf(result, path, parameters=getattr(window, "last_parameters", {}))
            summary.set(f"PDF report exported: {path}")
        except (RuntimeError, ValueError, OSError) as error:
            messagebox.showerror("PDF export", str(error))

    def export_xlsx():
        result = getattr(window, "last_result", None)
        if result is None:
            messagebox.showinfo("Excel export", "Run a simulation first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                             filetypes=[("Excel workbook", "*.xlsx")])
        if not path:
            return
        try:
            export_transient_xlsx(result, path, parameters=getattr(window, "last_parameters", {}))
            summary.set(f"Excel workbook exported: {path}")
        except (RuntimeError, ValueError, OSError) as error:
            messagebox.showerror("Excel export", str(error))


    def save_to_project():
        result = getattr(window, "last_result", None)
        if result is None:
            messagebox.showinfo("Save to project", "Run a simulation first.")
            return
        snapshot = {}
        for key, value in result.items():
            if hasattr(value, "tolist"):
                snapshot[key] = value.tolist()
            elif isinstance(value, (str, int, float, bool)) or value is None:
                snapshot[key] = value
        calculation_id = save_snapshot_dialog(
            window, title=f"{topology.get()} {source_type.get()} transient simulation",
            module="Transient Simulation Studio",
            parameters=getattr(window, "last_parameters", {}), results=snapshot)
        if calculation_id:
            summary.set(f"Saved calculation #{calculation_id} to project archive.")

    def export_png():
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                             filetypes=[("PNG image", "*.png")])
        if path:
            figure.savefig(path, dpi=180, bbox_inches="tight")
            summary.set(f"Plot exported: {path}")

    actions = ttk.Frame(root)
    actions.pack(fill="x", pady=(8, 0), before=canvas.get_tk_widget())
    ttk.Button(actions, text="Run simulation", command=simulate).pack(side="left", expand=True, fill="x")
    ttk.Button(actions, text="Export CSV", command=export_csv).pack(side="left", expand=True, fill="x", padx=4)
    ttk.Button(actions, text="Export PNG", command=export_png).pack(side="left", expand=True, fill="x")
    ttk.Button(actions, text="HTML report", command=export_report).pack(side="left", expand=True, fill="x", padx=4)
    ttk.Button(actions, text="PDF", command=export_pdf).pack(side="left", expand=True, fill="x", padx=4)
    ttk.Button(actions, text="Excel", command=export_xlsx).pack(side="left", expand=True, fill="x", padx=4)
    ttk.Button(actions, text="Save to project", command=save_to_project).pack(side="left", expand=True, fill="x", padx=4)
    simulate()
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_studio()
