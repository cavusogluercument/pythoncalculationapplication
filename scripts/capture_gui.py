"""Capture real Tkinter workspace windows under Xvfb for repository documentation.

Each screenshot is captured from the running application window with ImageMagick.
The script discovers GUI modules and records a manifest of successful captures.
"""
import importlib
import subprocess
import time
import tkinter as tk
from pathlib import Path

from PIL import Image

from calc_suite.workspaces import WORKSPACES

OUTPUT = Path("docs/screenshots")
OUTPUT.mkdir(parents=True, exist_ok=True)
CAPTURED = []


def safe_name(value):
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in value).strip("-")


def capture_window(root, filename):
    root.update_idletasks()
    root.deiconify()
    root.lift()
    root.update()
    if not root.winfo_viewable():
        root.wait_visibility()
    path = OUTPUT / filename
    for _ in range(4):
        root.update_idletasks()
        root.update()
        time.sleep(0.25)
        subprocess.run(
            ["import", "-silent", "-window", str(root.winfo_id()), str(path)],
            check=True, timeout=20,
        )
        with Image.open(path) as screenshot:
            rgb = screenshot.convert("RGB")
            if (rgb.width >= 400 and rgb.height >= 300
                    and len(rgb.getcolors(maxcolors=256) or range(257)) > 12
                    and path.stat().st_size >= 1000):
                CAPTURED.append(filename)
                return
    path.unlink(missing_ok=True)
    raise RuntimeError(f"Screenshot is blank or incomplete: {path}")


def capture_main_calculator():
    from calc_suite.gui import run

    original = tk.Tk.mainloop
    from calc_suite import gui

    # Do not persist documentation examples in a real user history.
    original_load, original_save = gui.load_history, gui.save_history
    gui.load_history = list
    gui.save_history = lambda _records: None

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
        gui.load_history, gui.save_history = original_load, original_save


def capture_workspace(module_name, launcher):
    module = importlib.import_module(module_name)
    launch = getattr(module, launcher)
    original = tk.Tk.mainloop
    captured = []

    def one_window(root, *args, **kwargs):
        filename = f"{safe_name(module_name.rsplit('.', 1)[-1].removesuffix('_gui'))}.png"
        try:
            capture_window(root, filename)
            captured.append(filename)
        finally:
            root.destroy()

    tk.Tk.mainloop = one_window
    try:
        launch()
    finally:
        tk.Tk.mainloop = original
    return bool(captured)


def main():
    # Prevent a stale image from masquerading as a successful capture.
    for image in OUTPUT.glob("*.png"):
        image.unlink()
    capture_main_calculator()
    failures = []
    for _, module, launcher in WORKSPACES:
        module_name = f"calc_suite.{module}"
        try:
            if not capture_workspace(module_name, launcher):
                failures.append(f"{module_name}: no screenshot captured")
        except Exception as error:  # noqa: BLE001 - report every workspace failure, then fail the capture run
            failures.append(f"{module_name}: {type(error).__name__}: {error}")
            if tk._default_root is not None:
                tk._default_root.destroy()
    (OUTPUT / "manifest.txt").write_text(
        "Actual application screenshots\n"
        + "\n".join(CAPTURED)
        + "\n\nCapture issues\n"
        + ("\n".join(failures) if failures else "None")
        + "\n",
        encoding="utf-8",
    )
    print(f"Captured {len(CAPTURED)} actual application windows.")
    print("\n".join(CAPTURED))
    if failures:
        raise SystemExit("Capture issues:\n" + "\n".join(failures))
    if len(CAPTURED) != 3 + len(WORKSPACES):
        raise SystemExit("Unexpected screenshot count.")


if __name__ == "__main__":
    main()
