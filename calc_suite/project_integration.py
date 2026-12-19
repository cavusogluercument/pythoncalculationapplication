"""Reusable UI helpers for saving calculation snapshots to engineering projects."""

import tkinter as tk
from tkinter import messagebox, ttk

from .project_store import ProjectStore


def _json_safe(value):
    """Convert NumPy values and nested containers to strict JSON-compatible data."""
    if hasattr(value, "tolist"):
        return _json_safe(value.tolist())
    if hasattr(value, "item"):
        return _json_safe(value.item())
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


def save_snapshot_dialog(parent, *, title, module, parameters, results, store=None):
    """Let the user choose an existing project and archive a calculation snapshot."""
    database = store or ProjectStore()
    projects = database.list_projects()
    if not projects:
        messagebox.showinfo("Save to project",
                            "Create a project in Engineering Project Manager first.",
                            parent=parent)
        return None
    dialog = tk.Toplevel(parent)
    dialog.title("Save calculation to project")
    dialog.transient(parent)
    dialog.grab_set()
    dialog.resizable(False, False)
    panel = ttk.Frame(dialog, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="Choose destination project").pack(anchor="w")
    labels = [f"{item['name']} (#{item['id']})" for item in projects]
    choice = tk.StringVar(value=labels[0])
    ttk.Combobox(panel, textvariable=choice, values=labels,
                 state="readonly", width=42).pack(fill="x", pady=8)
    status = tk.StringVar(value="The calculation inputs and results will be stored locally.")
    ttk.Label(panel, textvariable=status, wraplength=340).pack(anchor="w", pady=4)
    outcome = {"calculation_id": None}

    def save():
        index = labels.index(choice.get())
        project = projects[index]
        try:
            outcome["calculation_id"] = database.add_calculation(
                project["id"], title, module, _json_safe(parameters), _json_safe(results))
            dialog.destroy()
        except (TypeError, ValueError, KeyError, OSError) as error:
            status.set(str(error))

    actions = ttk.Frame(panel)
    actions.pack(fill="x", pady=(10, 0))
    ttk.Button(actions, text="Cancel", command=dialog.destroy).pack(side="right")
    ttk.Button(actions, text="Save snapshot", command=save).pack(side="right", padx=6)
    parent.wait_window(dialog)
    return outcome["calculation_id"]
