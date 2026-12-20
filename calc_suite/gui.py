"""Dark desktop calculator using the Python standard library."""

import csv
import math
import os
import tkinter as tk
from datetime import datetime, timezone
from tkinter import filedialog, messagebox, ttk

from . import core, electrical, engineering, linear, science
from .history_store import load_history, save_history

OPERATIONS = {
    "Series RLC impedance": (electrical.rlc_impedance, ("Resistance (Ω)", "Inductance (H)", "Capacitance (F)", "Frequency (Hz)"), "Ω"),
    "Three-phase active power": (electrical.three_phase_power, ("Line voltage (V)", "Line current (A)", "Power factor"), "W"),
    "Transformer voltage": (electrical.transformer_voltage, ("Primary voltage (V)", "Primary turns", "Secondary turns"), "V"),
    "Voltage divider": (electrical.voltage_divider, ("Voltage (V)", "R1 (Ω)", "R2 (Ω)"), "V"),
    "Capacitor energy": (electrical.capacitor_energy, ("Capacitance (F)", "Voltage (V)"), "J"),
    "Kinetic energy": (science.kinetic_energy, ("Mass (kg)", "Velocity (m/s)"), "J"),
    "Ideal gas pressure": (science.ideal_gas_pressure, ("Moles", "Temperature (K)", "Volume (m³)"), "Pa"),
    "Logarithm": (science.logarithm, ("Value", "Base"), ""),
    "Sine": (science.sine_degrees, ("Angle (degrees)",), ""),
    "Cosine": (lambda angle: math.cos(math.radians(angle)), ("Angle (degrees)",), ""),
    "Square root": (math.sqrt, ("Value",), ""),
    "Exponential": (math.exp, ("Value",), ""),
    "Subtraction": (core.subtract, ("A", "B"), ""),
    "Multiplication": (core.multiply, ("A", "B"), ""),
    "Ohm voltage": (core.ohms_law_voltage, ("Current (A)", "Resistance (Ω)"), "V"),
    "Matrix determinant": (linear.determinant2, ("a", "b", "c", "d"), ""),
    "Linear system": (linear.solve2, ("a", "b", "c", "d", "e", "f"), ""),
    "Addition": (core.add, ("A", "B"), ""),
    "Division": (core.divide, ("Dividend", "Divisor"), ""),
    "Triangle area": (core.triangle_area, ("Base (m)", "Height (m)"), "m²"),
    "Hypotenuse": (core.hypotenuse, ("A (m)", "B (m)"), "m"),
    "Quadratic roots": (core.quadratic_roots, ("a", "b", "c"), ""),
    "DC power": (engineering.power, ("Voltage (V)", "Current (A)"), "W"),
    "Parallel resistance": (engineering.parallel_resistance, ("R1 (Ω)", "R2 (Ω)"), "Ω"),
    "RC cutoff": (engineering.rc_cutoff, ("Resistance (Ω)", "Capacitance (F)"), "Hz"),
    "LC resonance": (engineering.lc_resonance, ("Inductance (H)", "Capacitance (F)"), "Hz"),
    "Half-life": (core.half_life_remaining, ("Initial amount", "Half-life", "Elapsed time"), ""),
}


TR = {
    "Series RLC impedance": "Seri RLC empedansı", "Three-phase active power": "Üç faz aktif güç",
    "Transformer voltage": "Transformatör gerilimi", "Voltage divider": "Gerilim bölücü",
    "Capacitor energy": "Kondansatör enerjisi", "Frequency (Hz)": "Frekans (Hz)",
    "Line voltage (V)": "Hat gerilimi (V)", "Line current (A)": "Hat akımı (A)",
    "Power factor": "Güç faktörü", "Primary voltage (V)": "Primer gerilim (V)",
    "Primary turns": "Primer sarım", "Secondary turns": "Sekonder sarım",
    "Matrix determinant": "Matris determinantı", "Linear system": "Lineer denklem sistemi",
    "Kinetic energy": "Kinetik enerji", "Ideal gas pressure": "İdeal gaz basıncı",
    "Logarithm": "Logaritma", "Sine": "Sinüs", "Cosine": "Kosinüs",
    "Square root": "Karekök", "Exponential": "Üstel fonksiyon",
    "Subtraction": "Çıkarma", "Multiplication": "Çarpma", "Ohm voltage": "Ohm gerilimi",
    "Addition": "Toplama", "Division": "Bölme", "Triangle area": "Üçgen alanı",
    "Hypotenuse": "Hipotenüs", "Quadratic roots": "İkinci derece denklem",
    "DC power": "DC güç", "Parallel resistance": "Paralel direnç",
    "RC cutoff": "RC kesim frekansı", "LC resonance": "LC rezonansı", "Half-life": "Yarı ömür",
    "Mass (kg)": "Kütle (kg)", "Velocity (m/s)": "Hız (m/s)", "Moles": "Mol",
    "Temperature (K)": "Sıcaklık (K)", "Volume (m³)": "Hacim (m³)",
    "Value": "Değer", "Base": "Taban", "Angle (degrees)": "Açı (derece)",
    "Current (A)": "Akım (A)", "Resistance (Ω)": "Direnç (Ω)",
    "Dividend": "Bölünen", "Divisor": "Bölen", "Base (m)": "Taban (m)",
    "Height (m)": "Yükseklik (m)", "Voltage (V)": "Gerilim (V)",
    "Capacitance (F)": "Kapasitans (F)", "Inductance (H)": "Endüktans (H)",
    "Initial amount": "Başlangıç miktarı", "Elapsed time": "Geçen süre",
    "SELECT CALCULATION": "HESAPLAMA SEÇİN", "Ready": "Hazır",
    "Calculate": "Hesapla", "Session history": "Oturum geçmişi",
    "Copy result": "Sonucu kopyala", "Clear history": "Geçmişi temizle",
    "Export CSV": "CSV aktar", "Export": "Dışa aktar",
    "No calculations to export.": "Aktarılacak hesaplama yok.",
    "Calculation history saved.": "Hesaplama geçmişi kaydedildi.",
    "Export failed": "Aktarma başarısız", "Error": "Hata",
    "SCIENTIFIC & ENGINEERING TOOLKIT  •  DESKTOP": "BİLİMSEL VE MÜHENDİSLİK ARAÇLARI",
}


def run() -> None:
    language = os.environ.get("CALC_SUITE_LANG", "en").lower()

    def tr(value):
        return TR.get(value, value) if language == "tr" else value

    operations = {tr(key): value for key, value in OPERATIONS.items()}
    root = tk.Tk()
    root.title("Python Calculation Suite")
    root.geometry("1100x950")
    root.minsize(800, 740)
    root.configure(bg="#101827")
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background="#101827", foreground="#e5edf8", font=("Segoe UI", 11))
    style.configure("TEntry", fieldbackground="#263449", foreground="white")
    style.configure("TCombobox", fieldbackground="#263449", background="#263449", foreground="#e5edf8", arrowcolor="#5eead4")
    style.map("TCombobox", fieldbackground=[("readonly", "#263449"), ("!disabled", "#263449")], foreground=[("readonly", "#e5edf8")])
    style.configure("TButton", background="#087e8b", foreground="white", padding=12)
    style.map("TButton", background=[("active", "#0c9ba8")])
    style.configure("Workspace.TButton", padding=5)
    style.configure("Result.TLabel", foreground="#5eead4", font=("Segoe UI", 20, "bold"))
    panel = ttk.Frame(root, padding=24)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="∑  CALCULATION SUITE", font=("Segoe UI", 22, "bold")).pack(anchor="w")
    ttk.Label(panel, text=tr("SCIENTIFIC & ENGINEERING TOOLKIT  •  DESKTOP")).pack(anchor="w", pady=(0, 16))
    ttk.Separator(panel).pack(fill="x", pady=(0, 14))
    search = tk.StringVar()
    ttk.Label(panel, text="Search calculations").pack(anchor="w")
    ttk.Entry(panel, textvariable=search).pack(fill="x", pady=(0, 10))
    ttk.Label(panel, text=tr("SELECT CALCULATION")).pack(anchor="w", pady=(0, 6))
    choice = tk.StringVar(value=tr("Addition"))
    selector = ttk.Combobox(panel, textvariable=choice, values=list(operations), state="readonly")
    selector.pack(fill="x")
    fields = ttk.Frame(panel)
    fields.pack(fill="x", pady=12)
    entries = []
    result = tk.StringVar(value=tr("Ready"))
    records = load_history()
    history = tk.Listbox(panel, bg="#1c293b", fg="white", height=6)
    for timestamp, operation, inputs, output in records:
        history.insert(tk.END, f"{operation}: {output}")

    def rebuild(_event=None):
        for child in fields.winfo_children():
            child.destroy()
        entries.clear()
        for label in operations[choice.get()][1]:
            ttk.Label(fields, text=tr(label)).pack(anchor="w")
            entry = ttk.Entry(fields)
            entry.pack(fill="x", pady=(0, 6))
            entries.append(entry)
        result.set(tr("Ready"))

    def calculate():
        function, _, unit = operations[choice.get()]
        try:
            values = [float(entry.get().replace(",", ".")) for entry in entries]
            if not all(map(math.isfinite, values)):
                raise ValueError("Inputs must be finite.")
            answer = function(*values)
            output = f"{answer:.10g}" if isinstance(answer, float) else str(answer)
            result.set(f"{output} {unit}".strip())
            history.insert(0, f"{choice.get()}: {result.get()}")
            records.append((datetime.now(timezone.utc).isoformat(), choice.get(), str(values), result.get()))
            records[:] = records[-5000:]
            try:
                save_history(records)
            except OSError as error:
                messagebox.showwarning("History", f"Could not save history: {error}")
        except (ValueError, ArithmeticError) as error:
            result.set(f"{tr('Error')}: {error}")

    selector.bind("<<ComboboxSelected>>", rebuild)
    ttk.Button(panel, text=tr("Calculate"), command=calculate).pack(fill="x")
    ttk.Label(panel, textvariable=result, style="Result.TLabel", wraplength=480).pack(pady=12)
    ttk.Label(panel, text=tr("Session history")).pack(anchor="w")
    history.pack(fill="both", expand=True)
    footer = ttk.Frame(panel)
    footer.pack(fill="x", pady=(12, 0))
    ttk.Button(footer, text=tr("Copy result"), command=lambda: copy_result()).pack(side="left")
    ttk.Button(footer, text=tr("Clear history"), command=lambda: clear_history()).pack(side="right")

    ttk.Button(footer, text=tr("Export CSV"), command=lambda: export_csv()).pack(side="left", padx=8)

    def clear_history():
        history.delete(0, tk.END)
        records.clear()
        try:
            save_history(records)
        except OSError as error:
            messagebox.showerror("History", str(error))

    def export_csv():
        if not records:
            messagebox.showinfo(tr("Export"), tr("No calculations to export."))
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(("UTC time", "Operation", "Inputs", "Result"))
                writer.writerows(records)
        except OSError as error:
            messagebox.showerror(tr("Export failed"), str(error))
        else:
            messagebox.showinfo(tr("Export"), tr("Calculation history saved."))

    def copy_result():
        root.clipboard_clear()
        root.clipboard_append(result.get())

    from importlib import import_module

    studios = {
        "Matrix Studio": ("matrix_gui", "open_studio"),
        "Calculus Studio": ("calculus_gui", "open_calculus"),
        "Integral Visualizer": ("integral_visualizer_gui", "open_integral_visualizer"),
        "Graphing Studio": ("graph_gui", "open_graph"),
        "Algebra Studio": ("algebra_gui", "open_algebra"),
        "Complex Numbers Studio": ("complex_gui", "open_complex_numbers"),
        "Control Systems Studio": ("control_gui", "open_control"),
        "AC Phasor & Power Analysis": ("ac_circuit_gui", "open_studio"),
        "Statistics Studio": ("statistics_gui", "open_statistics"),
        "Machine Learning Studio": ("ml_gui", "open_ml"),
        "Mechanical Engineering Studio": ("mechanical_gui", "open_mechanical"),
        "Physics Studio": ("physics_gui", "open_physics"),
        "Chemistry Studio": ("chemistry_gui", "open_chemistry"),
        "Unit Converter": ("units_gui", "open_units"),
        "Project Manager": ("project_manager_gui", "open_project_manager"),
    }
    navigation = ttk.LabelFrame(panel, text="Workspaces", padding=8)
    navigation.pack(fill="x", pady=8)

    def launch(name):
        module, function = studios[name]
        try:
            getattr(import_module("." + module, __package__), function)(root)
        except (ImportError, AttributeError) as error:
            messagebox.showerror("Workspace unavailable", str(error))

    categories = {
        "Mathematics": ("Matrix Studio", "Calculus Studio", "Integral Visualizer", "Graphing Studio", "Algebra Studio", "Complex Numbers Studio"),
        "Engineering": ("Control Systems Studio", "AC Phasor & Power Analysis", "Mechanical Engineering Studio", "Project Manager"),
        "Science & data": ("Statistics Studio", "Machine Learning Studio", "Physics Studio", "Chemistry Studio", "Unit Converter"),
    }
    for column, (category, names) in enumerate(categories.items()):
        navigation.columnconfigure(column, weight=1)
        group = ttk.Frame(navigation)
        group.grid(row=0, column=column, sticky="nsew", padx=4)
        ttk.Label(group, text=category).pack(anchor="w")
        for name in names:
            ttk.Button(group, text=name, style="Workspace.TButton", command=lambda n=name: launch(n)).pack(fill="x", pady=2)
    def filter_operations(*_args):
        query = search.get().casefold().strip()
        filtered = [name for name in operations if query in name.casefold()]
        selector.configure(values=filtered)
        if filtered and choice.get() not in filtered:
            choice.set(filtered[0])
            rebuild()

    search.trace_add("write", filter_operations)
    root.bind("<Return>", lambda _event: calculate())
    rebuild()
    root.mainloop()


if __name__ == "__main__":
    run()
