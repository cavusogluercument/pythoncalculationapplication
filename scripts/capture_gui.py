"""Capture actual Tkinter windows under Xvfb."""
import subprocess
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from calc_suite.gui import run

original = tk.Tk.mainloop


def capture(root):
    folder = Path("docs/screenshots")
    folder.mkdir(parents=True, exist_ok=True)
    panel = root.winfo_children()[0]
    selector = next(w for w in panel.winfo_children() if isinstance(w, ttk.Combobox))
    fields = next(w for w in panel.winfo_children() if isinstance(w, ttk.Frame))
    button = next(w for w in panel.winfo_children() if isinstance(w, ttk.Button))
    root.update()

    def snap(name):
        root.update()
        subprocess.run(["import", "-window", str(root.winfo_id()), str(folder / name)], check=True)

    snap("home.png")
    for operation, values, name in [("Triangle area", ["12", "8"], "mathematics.png"), ("DC power", ["24", "2.5"], "engineering.png")]:
        selector.set(operation)
        selector.event_generate("<<ComboboxSelected>>")
        root.update()
        entries = [w for w in fields.winfo_children() if isinstance(w, ttk.Entry)]
        for entry, value in zip(entries, values):
            entry.insert(0, value)
        button.invoke()
        snap(name)
    root.destroy()


tk.Tk.mainloop = capture
run()
