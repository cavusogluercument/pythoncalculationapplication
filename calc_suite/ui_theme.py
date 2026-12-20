"""Shared visual theme for the main calculator and standalone workspaces."""

import tkinter as tk
from tkinter import ttk


def apply_theme(root):
    root.configure(bg="#101827")
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background="#101827", foreground="#e5edf8", font=("Segoe UI", 10))
    style.configure("TEntry", fieldbackground="#263449", foreground="white")
    style.configure("TCombobox", fieldbackground="#263449", background="#263449",
                    foreground="#e5edf8", arrowcolor="#5eead4")
    style.map("TCombobox", fieldbackground=[("readonly", "#263449"), ("!disabled", "#263449")],
              foreground=[("readonly", "#e5edf8")])
    style.configure("TButton", background="#087e8b", foreground="white", padding=(8, 4), width=0)
    style.map("TButton", background=[("active", "#0c9ba8")])
    style.configure("Workspace.TButton", padding=3)
    style.configure("Result.TLabel", foreground="#5eead4", font=("Segoe UI", 20, "bold"))
    style.configure("Treeview", fieldbackground="#1c293b", background="#1c293b", foreground="white")
    style.configure("Treeview.Heading", background="#263449", foreground="#e5edf8")


def create_window(parent=None):
    if parent is not None:
        return tk.Toplevel(parent, bg="#101827")
    root = tk.Tk()
    apply_theme(root)
    return root
