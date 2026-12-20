"""Open every registered workspace using a real Tk display under Xvfb or Windows."""

import os
import pkgutil
import sys
import tkinter as tk

import pytest

import calc_suite
from calc_suite.workspaces import WORKSPACES, launch_workspace


def test_registry_covers_all_workspace_modules():
    discovered = {item.name for item in pkgutil.iter_modules(calc_suite.__path__)
                  if item.name.endswith("_gui")}
    registered = {module for _, module, _ in WORKSPACES}
    assert registered == discovered
    assert len(registered) == len(WORKSPACES)


@pytest.mark.skipif(not os.environ.get("DISPLAY") and sys.platform != "win32",
                    reason="Requires a desktop display")
@pytest.mark.parametrize(("module", "launcher"), [(m, f) for _, m, f in WORKSPACES])
def test_workspace_opens(module, launcher):
    root = tk.Tk()
    root.withdraw()
    errors = []
    root.report_callback_exception = lambda *args: errors.append(args)
    try:
        launch_workspace(module, launcher, root)
        root.update()
        assert any(isinstance(child, tk.Toplevel) for child in root.winfo_children())
        assert not errors
    finally:
        root.destroy()
