"""Desktop project manager for the Python Calculation Suite."""

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from .project_report_exports import export_project_pdf, export_project_xlsx
from .project_store import ProjectStore
from .ui_theme import create_window


def open_project_manager(parent=None, store=None):
    database = store or ProjectStore()
    window = create_window(parent)
    window.title("Engineering Project Manager")
    window.geometry("940x650")
    window.minsize(760, 500)
    style = ttk.Style(window)
    style.configure("ProjectTitle.TLabel", font=("Segoe UI", 19, "bold"))
    style.configure("Muted.TLabel", foreground="#64748b")
    panel = ttk.Frame(window, padding=18)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="ENGINEERING PROJECT MANAGER",
              style="ProjectTitle.TLabel").pack(anchor="w")
    ttk.Label(panel, text="Organize projects, archive calculations and keep engineering work traceable.",
              style="Muted.TLabel").pack(anchor="w", pady=(2, 14))

    body = ttk.Panedwindow(panel, orient="horizontal")
    body.pack(fill="both", expand=True)
    left = ttk.Frame(body, padding=(0, 0, 12, 0))
    right = ttk.Frame(body)
    body.add(left, weight=1)
    body.add(right, weight=2)
    ttk.Label(left, text="PROJECTS", font=("Segoe UI", 11, "bold")).pack(anchor="w")
    columns = ("name", "count", "updated")
    projects = ttk.Treeview(left, columns=columns, show="headings", height=16)
    projects.heading("name", text="Project")
    projects.heading("count", text="Calculations")
    projects.heading("updated", text="Last updated")
    projects.column("name", width=175)
    projects.column("count", width=78, anchor="center")
    projects.column("updated", width=125)
    projects.pack(fill="both", expand=True, pady=8)
    actions = ttk.Frame(left)
    actions.pack(fill="x")
    ttk.Label(right, text="PROJECT OVERVIEW", font=("Segoe UI", 11, "bold")).pack(anchor="w")
    overview = tk.StringVar(value="Select a project to inspect its details.")
    ttk.Label(right, textvariable=overview, justify="left", wraplength=470).pack(anchor="w", pady=8)
    ttk.Label(right, text="CALCULATION ARCHIVE", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 4))
    archive = ttk.Treeview(right, columns=("module", "title", "date"), show="headings", height=13)
    for key, label, width in (("module", "Module", 125), ("title", "Calculation", 190),
                              ("date", "Created", 145)):
        archive.heading(key, text=label)
        archive.column(key, width=width)
    archive.pack(fill="both", expand=True)
    status = tk.StringVar(value="Local SQLite database ready.")
    ttk.Label(panel, textvariable=status, style="Muted.TLabel").pack(anchor="w", pady=(10, 0))
    selected = {}

    def refresh():
        projects.delete(*projects.get_children())
        selected.clear()
        for item in database.list_projects():
            iid = str(item["id"])
            selected[iid] = item
            projects.insert("", "end", iid=iid, values=(
                item["name"], item["calculation_count"], item["updated_at"][:16].replace("T", " ")))
        archive.delete(*archive.get_children())
        overview.set("Select a project to inspect its details.")

    def selected_project():
        chosen = projects.selection()
        return selected.get(chosen[0]) if chosen else None

    def show_project(_event=None):
        item = selected_project()
        archive.delete(*archive.get_children())
        if not item:
            return
        overview.set(f"{item['name']}\n\n{item['description'] or 'No description.'}\n\n"
                     f"Created: {item['created_at']}\nUpdated: {item['updated_at']}\n"
                     f"Calculations: {item['calculation_count']}")
        for calculation in database.list_calculations(item["id"]):
            archive.insert("", "end", values=(calculation["module"], calculation["title"],
                                               calculation["created_at"][:16].replace("T", " ")))
        status.set(f"Project #{item['id']} selected.")

    def create():
        name = simpledialog.askstring("New project", "Project name:", parent=window)
        if name is None:
            return
        description = simpledialog.askstring("New project", "Description (optional):",
                                             parent=window) or ""
        try:
            database.create_project(name, description)
            refresh()
            status.set("Project created.")
        except (ValueError, OSError) as error:
            messagebox.showerror("Project creation", str(error), parent=window)

    def rename():
        item = selected_project()
        if not item:
            messagebox.showinfo("Rename", "Select a project first.", parent=window)
            return
        name = simpledialog.askstring("Rename project", "Project name:",
                                      initialvalue=item["name"], parent=window)
        if name is None:
            return
        try:
            database.update_project(item["id"], name=name)
            refresh()
            projects.selection_set(str(item["id"]))
            show_project()
        except (ValueError, KeyError) as error:
            messagebox.showerror("Rename", str(error), parent=window)

    def archive_project():
        item = selected_project()
        if not item:
            messagebox.showinfo("Archive", "Select a project first.", parent=window)
            return
        database.archive_project(item["id"])
        refresh()
        status.set("Project archived. It remains stored and can be recovered through the database API.")


    def export_project():
        item = selected_project()
        if not item:
            messagebox.showinfo("Export", "Select a project first.", parent=window)
            return
        path = filedialog.asksaveasfilename(parent=window, defaultextension=".json",
            initialfile="project_export.json",
            filetypes=[("Calculation Suite project", "*.json")])
        if not path:
            return
        try:
            database.export_project(item["id"], path)
            status.set("Project exported: " + path)
        except (OSError, ValueError, KeyError) as error:
            messagebox.showerror("Export", str(error), parent=window)


    def export_report(kind):
        item = selected_project()
        if not item:
            messagebox.showinfo("Project report", "Select a project first.", parent=window)
            return
        is_pdf = kind == "PDF"
        extension = ".pdf" if is_pdf else ".xlsx"
        filename = "engineering_project_report" + extension
        filetypes = [("PDF report", "*.pdf")] if is_pdf else [("Excel workbook", "*.xlsx")]
        path = filedialog.asksaveasfilename(parent=window, defaultextension=extension,
                                             initialfile=filename, filetypes=filetypes)
        if not path:
            return
        try:
            exporter = export_project_pdf if is_pdf else export_project_xlsx
            exporter(database, item["id"], path)
            status.set(kind + " project report exported: " + path)
            messagebox.showinfo("Project report", kind + " report created successfully.", parent=window)
        except (OSError, ValueError, KeyError, RuntimeError) as error:
            messagebox.showerror("Project report", str(error), parent=window)

    def import_project():
        path = filedialog.askopenfilename(parent=window,
            filetypes=[("Calculation Suite project", "*.json")])
        if not path:
            return
        try:
            project_id = database.import_project(path)
            refresh()
            projects.selection_set(str(project_id))
            show_project()
            status.set("Project imported: " + path)
        except (OSError, ValueError, KeyError, TypeError) as error:
            messagebox.showerror("Import", str(error), parent=window)

    def delete():
        item = selected_project()
        if not item:
            messagebox.showinfo("Delete", "Select a project first.", parent=window)
            return
        if not messagebox.askyesno("Delete project",
                                   f"Delete '{item['name']}' and its archived calculations?",
                                   parent=window):
            return
        database.delete_project(item["id"])
        refresh()
        status.set("Project and its calculations deleted.")

    ttk.Button(actions, text="New", command=create).pack(side="left", fill="x", expand=True)
    ttk.Button(actions, text="Rename", command=rename).pack(side="left", fill="x", expand=True, padx=3)
    ttk.Button(actions, text="Archive", command=archive_project).pack(side="left", fill="x", expand=True)
    ttk.Button(actions, text="Delete", command=delete).pack(side="left", fill="x", expand=True, padx=(3, 0))
    transfer = ttk.Frame(left)
    transfer.pack(fill="x", pady=(6, 0))
    ttk.Button(transfer, text="Import JSON", command=import_project).pack(side="left", fill="x", expand=True)
    ttk.Button(transfer, text="Export JSON", command=export_project).pack(side="left", fill="x", expand=True, padx=(4, 0))
    reports = ttk.Frame(left)
    reports.pack(fill="x", pady=(6, 0))
    ttk.Button(reports, text="Export PDF report", command=lambda: export_report("PDF")).pack(side="left", fill="x", expand=True)
    ttk.Button(reports, text="Export Excel report", command=lambda: export_report("Excel")).pack(side="left", fill="x", expand=True, padx=(4, 0))
    projects.bind("<<TreeviewSelect>>", show_project)
    refresh()
    if parent is None:
        window.mainloop()
    return window


if __name__ == "__main__":
    open_project_manager()
