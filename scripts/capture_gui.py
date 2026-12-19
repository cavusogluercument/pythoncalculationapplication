"""Capture real Tkinter workspace windows under Xvfb for repository documentation.

Each screenshot is captured from the running application window with ImageMagick.
The script discovers GUI modules and records a manifest of successful captures.
"""
import importlib
import pkgutil
import subprocess
import tkinter as tk
from pathlib import Path

import calc_suite


OUTPUT = Path("docs/screenshots")
OUTPUT.mkdir(parents=True, exist_ok=True)
CAPTURED = []


def safe_name(value):
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in value).strip("-")


def capture_window(root, filename):
    root.update_idletasks()
    root.update()
    path = OUTPUT / filename
    subprocess.run(
        ["import", "-window", str(root.winfo_id()), str(path)],
        check=True,
        timeout=20,
    )
    if not path.is_file() or path.stat().st_size < 1000:
        raise RuntimeError(f"Screenshot was not created correctly: {path}")
    CAPTURED.append(filename)


def capture_main_calculator():
    from calc_suite.gui import run

    original = tk.Tk.mainloop

    def scripted_mainloop(root, *args, **kwargs):
        panel = root.winfo_children()[0]
        from tkinter import ttk
        selector = next(w for w in panel.winfo_children() if isinstance(w, ttk.Combobox))
        fields = next(w for w in panel.winfo_children() if isinstance(w, ttk.Frame))
        button = next(w for w in panel.winfo_children() if isinstance(w, ttk.Button))
        capture_window(root, "home.png")
        for operation, values, filename in [
            ("Triangle area", ["12", "8"], "mathematics.png"),
            ("DC power", ["24", "2.5"], "engineering.png"),
        ]:
            selector.set(operation)
            selector.event_generate("<<ComboboxSelected>>")
            root.update()
            entries = [w for w in fields.winfo_children() if isinstance(w, ttk.Entry)]
            for entry, value in zip(entries, values):
                entry.insert(0, value)
            button.invoke()
            capture_window(root, filename)
        root.destroy()

    tk.Tk.mainloop = scripted_mainloop
    try:
        run()
    finally:
        tk.Tk.mainloop = original


def capture_workspace(module_name):
    module = importlib.import_module(module_name)
    launch = (getattr(module, "open_studio", None) or getattr(module, "run", None) or next((getattr(module, name) for name in dir(module) if name.startswith("open_") and callable(getattr(module, name))), None))
    if not callable(launch):
        return False
    original = tk.Tk.mainloop
    captured = []

    def one_window(root, *args, **kwargs):
        title = root.title() or module_name.rsplit(".", 1)[-1]
        filename = f"{safe_name(module_name.rsplit('.', 1)[-1].removesuffix('_gui'))}.png"
        capture_window(root, filename)
        captured.append(filename)
        root.destroy()

    tk.Tk.mainloop = one_window
    try:
        launch()
    finally:
        tk.Tk.mainloop = original
    return bool(captured)


def main():
    capture_main_calculator()
    failures = []
    for item in sorted(pkgutil.iter_modules(calc_suite.__path__), key=lambda entry: entry.name):
        if not item.name.endswith("_gui") or item.name == "gui":
            continue
        module_name = f"calc_suite.{item.name}"
        try:
            if not capture_workspace(module_name):
                failures.append(f"{module_name}: no launch function")
        except Exception as error:  # keep capturing the remaining workspaces
            failures.append(f"{module_name}: {type(error).__name__}: {error}")
    (OUTPUT / "manifest.txt").write_text(
        "Actual application screenshots\\n"
        + "\\n".join(CAPTURED)
        + "\\n\\nCapture issues\\n"
        + ("\\n".join(failures) if failures else "None")
        + "\\n",
        encoding="utf-8",
    )
    print(f"Captured {len(CAPTURED)} actual application windows.")
    print("\\n".join(CAPTURED))
    if failures:
        print("Capture issues:")
        print("\\n".join(failures))



if __name__ == "__main__":
    main()
