"""Interactive grid-based DC Circuit Designer.

Click two grid points to place a selected two-terminal component. The first
click selects terminal A, the second terminal B. Node labels are electrical
nets; repeated node names connect components electrically.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from .circuit_design import CircuitDesign
from .project_integration import save_snapshot_dialog
from .ui_theme import create_window

GRID = 30
ORIGIN = (60, 60)


class CircuitDesigner:
    def __init__(self, root):
        self.root = root
        root.title("Circuit Designer — Python Calculation Suite")
        root.geometry("1120x760")
        self.design = CircuitDesign()
        self.pending = None
        self.mode = tk.StringVar(value="resistor")
        self.value = tk.StringVar(value="1000")
        self.frequency = tk.StringVar(value="50")
        self.node_counter = 0
        self.node_at = {}
        self.last_analysis = None
        self.status = tk.StringVar(value="Select a component, then click two grid points.")
        self._build()
        self.redraw()

    def _build(self):
        toolbar = ttk.Frame(self.root, padding=8)
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text="CIRCUIT DESIGNER", font=("Segoe UI", 16, "bold")).pack(side="left", padx=(0, 18))
        ttk.Combobox(toolbar, textvariable=self.mode, state="readonly", width=18,
                     values=("resistor", "capacitor", "inductor", "voltage_source", "current_source")).pack(side="left", padx=4)
        ttk.Entry(toolbar, textvariable=self.value, width=10).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Set ground", command=self.set_ground).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Solve DC", command=self.solve).pack(side="left", padx=4)
        ttk.Entry(toolbar, textvariable=self.frequency, width=7).pack(side="left", padx=2)
        ttk.Label(toolbar, text="Hz").pack(side="left")
        ttk.Button(toolbar, text="Solve AC", command=self.solve_ac).pack(side="left", padx=4)
        files = ttk.Frame(self.root, padding=(8, 0, 8, 6))
        files.pack(fill="x")
        ttk.Button(files, text="Save", command=self.save).pack(side="left", padx=4)
        ttk.Button(files, text="Open", command=self.load).pack(side="left", padx=4)
        ttk.Button(files, text="Export netlist", command=self.export_netlist).pack(side="left", padx=4)
        ttk.Button(files, text="Save to project", command=self.save_to_project).pack(side="left", padx=4)
        ttk.Button(files, text="Clear", command=self.clear).pack(side="left", padx=4)

        body = ttk.Frame(self.root)
        body.pack(fill="both", expand=True, padx=8, pady=4)
        self.canvas = tk.Canvas(body, bg="#101a2b", highlightthickness=0, width=820, height=600)
        side = ttk.Frame(body, padding=10, width=250)
        side.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        ttk.Label(side, text="WORKSPACE GUIDE", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        guide = ("1. Choose a component type and value.\n\n"
                 "2. Click two grid intersections to define its terminals.\n\n"
                 "3. Reuse a node name to connect components.\n\n"
                 "4. Select a ground node before solving.\n\n"
                 "Voltage source direction: first click → second click.\n"
                 "Current source direction: first click → second click.\n\n"
                 "DC: resistors and independent sources. AC: R, L, C and independent sources.")
        ttk.Label(side, text=guide, wraplength=220, justify="left").pack(anchor="w", pady=8)
        ttk.Label(side, text="RESULTS", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(14, 4))
        self.output = tk.Text(side, width=30, height=22, bg="#1c293b", fg="#e5edf8", wrap="word")
        self.output.pack(fill="both", expand=True)
        ttk.Label(self.root, textvariable=self.status, relief="sunken", anchor="w").pack(side="bottom", fill="x", before=body)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

    def snap(self, x, y):
        gx = round((x - ORIGIN[0]) / GRID)
        gy = round((y - ORIGIN[1]) / GRID)
        return ORIGIN[0] + gx * GRID, ORIGIN[1] + gy * GRID

    def node_for_position(self, point):
        for node, existing in self.node_at.items():
            if existing == point:
                return node
        self.node_counter += 1
        node = f"N{self.node_counter}"
        self.node_at[node] = point
        self.design.set_node_position(node, *point)
        return node

    def on_canvas_click(self, event):
        point = self.snap(event.x, event.y)
        node = self.node_for_position(point)
        if self.pending is None:
            self.pending = (node, point)
            self.status.set(f"Terminal A: {node}. Select terminal B.")
            self.redraw()
            return
        first_node, first_point = self.pending
        self.pending = None
        if node == first_node:
            self.status.set("Choose a different second terminal.")
            self.redraw()
            return
        try:
            value = float(self.value.get())
            self.design.add_component(self.mode.get(), first_node, node, value,
                                      (first_point[0] + point[0]) // 2,
                                      (first_point[1] + point[1]) // 2)
            self.status.set(f"Added {self.mode.get()} between {first_node} and {node}.")
        except ValueError as error:
            messagebox.showerror("Component input", str(error))
        self.redraw()

    def redraw(self):
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 820)
        height = max(self.canvas.winfo_height(), 600)
        for x in range(ORIGIN[0], width, GRID):
            self.canvas.create_line(x, 0, x, height, fill="#23334a")
        for y in range(ORIGIN[1], height, GRID):
            self.canvas.create_line(0, y, width, y, fill="#23334a")
        for component in self.design.components:
            a = tuple(self.design.node_positions.get(component.node_a, (component.x - 60, component.y)))
            b = tuple(self.design.node_positions.get(component.node_b, (component.x + 60, component.y)))
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            self.canvas.create_line(*a, mx - 18, my, fill="#d8e5f5", width=2)
            self.canvas.create_line(mx + 18, my, *b, fill="#d8e5f5", width=2)
            if component.kind == "resistor":
                self.canvas.create_rectangle(mx - 18, my - 9, mx + 18, my + 9,
                                             outline="#41d6c3", width=2)
                symbol = "R"
            elif component.kind == "capacitor":
                self.canvas.create_line(mx - 4, my - 12, mx - 4, my + 12, fill="#41d6c3", width=3)
                self.canvas.create_line(mx + 4, my - 12, mx + 4, my + 12, fill="#41d6c3", width=3)
                symbol = "C"
            elif component.kind == "inductor":
                for offset in (-12, 0, 12):
                    self.canvas.create_arc(mx + offset - 8, my - 9, mx + offset + 8, my + 9,
                                           start=0, extent=180, style="arc", outline="#41d6c3", width=2)
                symbol = "L"
            elif component.kind == "voltage_source":
                self.canvas.create_oval(mx - 13, my - 13, mx + 13, my + 13,
                                        outline="#f6c66b", width=2)
                self.canvas.create_text(mx, my, text="V", fill="#f6c66b")
                symbol = "V"
            else:
                self.canvas.create_oval(mx - 13, my - 13, mx + 13, my + 13,
                                        outline="#f6c66b", width=2)
                self.canvas.create_text(mx, my, text="I", fill="#f6c66b")
                symbol = "I"
            self.canvas.create_text(mx, my - 23, text=f"{symbol} {component.value:g}",
                                    fill="#e5edf8", font=("Segoe UI", 9))
        for node, (x, y) in self.design.node_positions.items():
            self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#41d6c3", outline="")
            label = f"{node} (GND)" if node == self.design.ground_node else node
            self.canvas.create_text(x + 9, y - 12, text=label, fill="#9fb3c9", anchor="w")
        if self.pending:
            x, y = self.pending[1]
            self.canvas.create_oval(x - 8, y - 8, x + 8, y + 8, outline="#f6c66b", width=2)

    def set_ground(self):
        if not self.node_at:
            messagebox.showinfo("Ground", "Place at least one component first.")
            return
        node = simpledialog.askstring("Ground node", "Enter an existing node name:")
        if node:
            if node not in self.node_at:
                messagebox.showerror("Ground", "That node does not exist.")
                return
            self.design.set_ground(node)
            self.redraw()
            self.status.set(f"Ground reference set to {node}.")

    def solve(self):
        try:
            result = self.design.solve_dc()
            self.last_analysis = {"kind": "DC", "parameters": {"schematic": self.design.to_dict()}, "results": {"node_voltages": result["node_voltages"], "resistor_currents": result["resistor_currents"], "voltage_source_currents": result["voltage_source_currents"]}}
            self.output.delete("1.0", "end")
            self.output.insert("end", "NODE VOLTAGES\n")
            for node, voltage in result["node_voltages"].items():
                self.output.insert("end", f"{node}: {voltage:.6g} V\n")
            self.output.insert("end", "\nRESISTOR CURRENTS\n")
            for a, b, current in result["resistor_currents"]:
                self.output.insert("end", f"{a} → {b}: {current:.6g} A\n")
            self.output.insert("end", "\nVOLTAGE SOURCE CURRENTS\n")
            for index, current in enumerate(result["voltage_source_currents"], 1):
                self.output.insert("end", f"V{index}: {current:.6g} A\n")
            self.status.set("DC operating point calculated successfully.")
        except ValueError as error:
            messagebox.showerror("DC analysis", str(error))


    def solve_ac(self):
        try:
            result = self.design.solve_ac(float(self.frequency.get()))
            self.last_analysis = {"kind": "AC", "parameters": {"schematic": self.design.to_dict(), "frequency_hz": float(self.frequency.get())}, "results": {"frequency_hz": result["frequency_hz"], "node_voltages_rms": {node: [value.real, value.imag] for node, value in result["node_voltages_rms"].items()}, "voltage_source_currents_rms": [[value.real, value.imag] for value in result["voltage_source_currents_rms"]]}}
            from .ac_circuit_solver import polar
            self.output.delete("1.0", "end")
            self.output.insert("end", f"AC NODE VOLTAGES — {result['frequency_hz']:g} Hz RMS\n")
            for node, voltage in result["node_voltages_rms"].items():
                magnitude, phase = polar(voltage)
                self.output.insert("end", f"{node}: {magnitude:.6g} ∠ {phase:.4g}° V\n")
            self.output.insert("end", "\nVOLTAGE SOURCE CURRENTS\n")
            for index, current in enumerate(result["voltage_source_currents_rms"], 1):
                magnitude, phase = polar(current)
                self.output.insert("end", f"V{index}: {magnitude:.6g} ∠ {phase:.4g}° A\n")
            self.status.set("AC phasor operating point calculated successfully.")
        except (ValueError, OverflowError) as error:
            messagebox.showerror("AC analysis", str(error))

    def save_to_project(self):
        if not self.last_analysis:
            messagebox.showinfo("Save to project", "Run DC or AC analysis first.")
            return
        saved = save_snapshot_dialog(self.root, title=self.last_analysis["kind"] + " circuit design",
            module="Circuit Designer", parameters=self.last_analysis["parameters"],
            results=self.last_analysis["results"])
        if saved:
            self.status.set("Saved circuit analysis #" + str(saved) + " to project archive.")

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".pcschematic",
                    filetypes=[("PCSchematic", "*.pcschematic"), ("JSON", "*.json")])
        if path:
            self.design.save(path)
            self.status.set(f"Saved: {path}")

    def load(self):
        path = filedialog.askopenfilename(filetypes=[("PCSchematic", "*.pcschematic *.json"),
                                                      ("All files", "*.*")])
        if path:
            try:
                self.design = CircuitDesign.load(path)
                self.node_at = dict(self.design.node_positions)
                self.node_counter = max([int(n[1:]) for n in self.node_at if n.startswith("N") and n[1:].isdigit()] or [0])
                self.pending = None
                self.redraw()
                self.status.set(f"Loaded: {path}")
            except (ValueError, OSError, KeyError) as error:
                messagebox.showerror("Open schematic", str(error))

    def export_netlist(self):
        path = filedialog.asksaveasfilename(defaultextension=".cir",
                                             filetypes=[("Circuit netlist", "*.cir")])
        if path:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(self.design.netlist())
            self.status.set(f"Netlist exported: {path}")

    def clear(self):
        self.design = CircuitDesign()
        self.node_at = {}
        self.node_counter = 0
        self.pending = None
        self.output.delete("1.0", "end")
        self.redraw()
        self.status.set("Canvas cleared.")


def open_studio(parent=None):
    root = create_window(parent)
    CircuitDesigner(root)
    if parent is None:
        root.mainloop()
    return root


if __name__ == "__main__":
    open_studio()
