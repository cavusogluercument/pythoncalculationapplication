"""Unit converter desktop workspace."""

from .ui_theme import create_window
import tkinter as tk
from tkinter import ttk

from .units import GROUPS, convert


def open_units(parent=None):
    window = create_window(parent)
    window.title("Unit Converter")
    window.geometry("600x400")
    panel = ttk.Frame(window, padding=20)
    panel.pack(fill="both", expand=True)
    group = tk.StringVar(value="Length")
    source = tk.StringVar()
    target = tk.StringVar()
    value = tk.StringVar(value="1")
    result = tk.StringVar()
    ttk.Label(panel, text="UNIT CONVERTER", font=("Segoe UI", 20, "bold")).pack(anchor="w")
    category = ttk.Combobox(panel, textvariable=group, values=list(GROUPS), state="readonly")
    category.pack(fill="x", pady=8)
    ttk.Entry(panel, textvariable=value).pack(fill="x")
    first = ttk.Combobox(panel, textvariable=source, state="readonly")
    second = ttk.Combobox(panel, textvariable=target, state="readonly")
    first.pack(fill="x", pady=6)
    second.pack(fill="x", pady=6)

    def refresh(_event=None):
        units = list(GROUPS[group.get()])
        first.configure(values=units)
        second.configure(values=units)
        source.set(units[0])
        target.set(units[1])
        result.set("")

    def calculate():
        try:
            answer = convert(float(value.get().replace(",", ".")), group.get(), source.get(), target.get())
            result.set(f"{answer:.12g} {target.get()}")
        except (ValueError, ArithmeticError) as error:
            result.set(str(error))

    category.bind("<<ComboboxSelected>>", refresh)
    ttk.Button(panel, text="Convert", command=calculate).pack(fill="x", pady=8)
    ttk.Label(panel, textvariable=result, font=("Segoe UI", 18)).pack()
    refresh()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_units()
