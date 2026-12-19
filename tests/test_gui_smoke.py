"""Open every workspace using a real Tk display under Xvfb."""

import importlib
import os
import tkinter as tk

import pytest

WORKSPACES = [
    ("matrix_gui", "open_studio"),
    ("calculus_gui", "open_calculus"),
    ("graph_gui", "open_graph"),
    ("algebra_gui", "open_algebra"),
    ("control_gui", "open_control"),
    ("statistics_gui", "open_statistics"),
    ("ml_gui", "open_ml"),
    ("mechanical_gui", "open_mechanical"),
    ("physics_gui", "open_physics"),
    ("chemistry_gui", "open_chemistry"),
    ("units_gui", "open_units"),
]


@pytest.mark.skipif(not os.environ.get("DISPLAY"), reason="Requires Xvfb or a display")
@pytest.mark.parametrize(("module", "launcher"), WORKSPACES)
def test_workspace_opens(module, launcher):
    root = tk.Tk()
    root.withdraw()
    errors = []
    root.report_callback_exception = lambda *args: errors.append(args)
    try:
        getattr(importlib.import_module(f"calc_suite.{module}"), launcher)(root)
        root.update()
        assert any(isinstance(child, tk.Toplevel) for child in root.winfo_children())
        assert not errors
    finally:
        root.destroy()
