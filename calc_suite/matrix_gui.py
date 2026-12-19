"""Interactive exact linear-system workspace."""

import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

from .matrix import cramer, determinant, inverse, solve
from .matrix_analysis import eigen_analysis, lu_decomposition, matrix_rank, qr_decomposition, trace
from .project_integration import save_snapshot_dialog


def open_studio(parent=None):
    window = tk.Toplevel(parent) if parent else tk.Tk()
    window.title("Matrix & Linear Algebra Studio")
    window.geometry("960x760")
    window.configure(bg="#101827")
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="MATRIX & LINEAR ALGEBRA STUDIO", font=("Segoe UI", 18, "bold")).pack()
    controls = ttk.Frame(panel)
    controls.pack(fill="x", pady=8)
    rows = tk.StringVar(value="3")
    cols = tk.StringVar(value="3")
    for label, variable in (("Equations", rows), ("Unknowns", cols)):
        ttk.Label(controls, text=label).pack(side="left", padx=5)
        ttk.Spinbox(controls, from_=1, to=10, textvariable=variable, width=4).pack(side="left")
    grid = ttk.Frame(panel)
    grid.pack(pady=10)
    output = tk.Text(panel, bg="#1c293b", fg="#e5edf8", wrap="word", height=16)
    cells = []
    last_trace = []
    method = tk.StringVar(value="Gauss-Jordan")
    ttk.Combobox(controls, textvariable=method, values=("Gauss-Jordan", "Cramer", "Determinant", "Inverse", "LU decomposition", "QR decomposition", "Eigenvalues / eigenvectors", "Rank", "Trace"), state="readonly", width=15).pack(side="right")

    def build():
        try:
            m, n = int(rows.get()), int(cols.get())
            if not (1 <= m <= 10 and 1 <= n <= 10):
                raise ValueError("Dimensions must be between 1 and 10.")
        except ValueError as error:
            output.delete("1.0", "end")
            output.insert("end", str(error))
            return
        for widget in grid.winfo_children():
            widget.destroy()
        cells.clear()
        for j in range(n + 1):
            ttk.Label(grid, text=f"x{j+1}" if j < n else "B").grid(row=0, column=j)
        for i in range(m):
            line = []
            for j in range(n + 1):
                entry = ttk.Entry(grid, width=7)
                entry.grid(row=i+1, column=j, padx=2, pady=2)
                entry.insert(0, "0")
                line.append(entry)
            cells.append(line)

    def calculate():
        last_trace.clear()
        output.delete("1.0", "end")
        try:
            values = [[entry.get().strip() for entry in row] for row in cells]
            matrix = [row[:-1] for row in values]
            rhs = [row[-1] for row in values]
            if method.get() in ("LU decomposition", "QR decomposition", "Eigenvalues / eigenvectors", "Rank", "Trace"):
                if method.get() == "LU decomposition":
                    permutation, lower, upper = lu_decomposition(matrix)
                    output.insert("end", f"Permutation swaps: {permutation}\\nL matrix:\\n{lower}\\n\\nU matrix:\\n{upper}")
                elif method.get() == "QR decomposition":
                    q, r = qr_decomposition(matrix)
                    output.insert("end", f"Q matrix:\\n{q}\\n\\nR matrix:\\n{r}")
                elif method.get() == "Eigenvalues / eigenvectors":
                    eigenvalues, eigenvectors = eigen_analysis(matrix)
                    output.insert("end", f"Eigenvalues (multiplicities):\\n{eigenvalues}\\n\\nEigenvectors (eigenvalue, multiplicity, basis):\\n{eigenvectors}")
                elif method.get() == "Rank":
                    output.insert("end", f"Rank: {matrix_rank(matrix)}")
                else:
                    output.insert("end", f"Trace: {trace(matrix)}")
                return
            if method.get() == "Determinant":
                output.insert("end", str(determinant(matrix)))
                return
            if method.get() == "Inverse":
                for row in inverse(matrix):
                    output.insert("end", "   ".join(map(str, row)) + "\n")
                return
            if method.get() == "Cramer":
                for i, value in enumerate(cramer(matrix, rhs), 1):
                    output.insert("end", f"x{i} = {value}\n")
                return
            result = solve(matrix, rhs)
            last_trace[:] = result.get("trace", [])
            output.insert("end", f"Status: {result['status']}\nRank: {result['rank']}\n")
            if result["solution"] is not None:
                for i, value in enumerate(result["solution"], 1):
                    output.insert("end", f"x{i} = {value}\n")
            output.insert("end", "\nReduced row echelon form:\n")
            for row in result["rref"]:
                output.insert("end", "   ".join(map(str, row)) + "\n")
            output.insert("end", "\nRow operations:\n" + "\n".join(result["steps"]))
        except (ValueError, ZeroDivisionError) as error:
            output.insert("end", f"Error: {error}")



    def show_step_viewer():
        if not last_trace:
            messagebox.showinfo("Step viewer", "Run Gauss-Jordan first.", parent=window)
            return
        viewer = tk.Toplevel(window)
        viewer.title("Gauss-Jordan — Step-by-step")
        viewer.geometry("720x520")
        viewer.configure(bg="#101827")
        heading = ttk.Label(viewer, text="GAUSS-JORDAN STEP VIEWER",
                            font=("Segoe UI", 16, "bold"))
        heading.pack(anchor="w", padx=16, pady=(16, 8))
        counter = tk.StringVar()
        operation = tk.StringVar()
        ttk.Label(viewer, textvariable=counter).pack(anchor="w", padx=16)
        ttk.Label(viewer, textvariable=operation, wraplength=680).pack(anchor="w", padx=16, pady=8)
        matrix_view = tk.Text(viewer, bg="#1c293b", fg="#e5edf8",
                              font=("Consolas", 12), wrap="none", height=12)
        matrix_view.pack(fill="both", expand=True, padx=16, pady=8)
        index = [0]

        def render():
            item = last_trace[index[0]]
            counter.set(f"Step {index[0] + 1} of {len(last_trace)}")
            operation.set(item["operation"])
            matrix_view.delete("1.0", "end")
            matrix_view.insert("end", "Augmented matrix [A | b]\\n\\n")
            for row in item["matrix"]:
                matrix_view.insert("end", "  [ " + "   ".join(str(value) for value in row) + " ]\\n")
            previous.configure(state="normal" if index[0] else "disabled")
            following.configure(state="normal" if index[0] < len(last_trace) - 1 else "disabled")

        controls = ttk.Frame(viewer)
        controls.pack(fill="x", padx=16, pady=12)
        previous = ttk.Button(controls, text="← Previous", command=lambda: move(-1))
        previous.pack(side="left")
        following = ttk.Button(controls, text="Next →", command=lambda: move(1))
        following.pack(side="left", padx=8)

        def move(delta):
            index[0] = max(0, min(len(last_trace) - 1, index[0] + delta))
            render()

        render()

    def save_to_project():
        result_text = output.get("1.0", "end").strip()
        if not result_text:
            messagebox.showinfo("Save to project", "Calculate a result first.", parent=window)
            return
        values = [[entry.get().strip() for entry in row] for row in cells]
        calculation_id = save_snapshot_dialog(
            window, title="Matrix " + method.get(), module="Matrix Studio",
            parameters={"method": method.get(), "matrix_and_rhs": values},
            results={"display": result_text})
        if calculation_id:
            tk.messagebox.showinfo("Project archive", "Saved calculation #" + str(calculation_id),
                                   parent=window)

    ttk.Button(controls, text="Resize matrix", command=build).pack(side="left", padx=12)
    ttk.Button(controls, text="Step viewer", command=show_step_viewer).pack(side="left", padx=4)
    ttk.Button(controls, text="Save to project", command=save_to_project).pack(side="left", padx=4)
    ttk.Button(panel, text="Calculate", command=calculate).pack(fill="x", pady=8)
    output.pack(fill="both", expand=True)
    build()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_studio()
