"""Machine learning evaluation workspace."""

from .ui_theme import create_window
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from .ml_metrics import classification_metrics, paired, regression_metrics, roc_auc


def open_ml(parent=None):
    window = create_window(parent)
    window.title("Machine Learning Evaluation Studio")
    window.geometry("850x700")
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    mode = tk.StringVar(value="Regression")
    ttk.Label(panel, text="MACHINE LEARNING EVALUATION", font=("Segoe UI", 18, "bold")).pack()
    ttk.Combobox(panel, textvariable=mode, state="readonly",
                 values=("Regression", "Binary classification", "ROC AUC")).pack(fill="x")
    fields = []
    for label, default in (("Actual values", "1,2,3,4"), ("Predictions / scores", "1,2.1,2.9,4")):
        ttk.Label(panel, text=label).pack(anchor="w")
        entry = ttk.Entry(panel)
        entry.insert(0, default)
        entry.pack(fill="x")
        fields.append(entry)
    output = tk.Text(panel, height=9)
    figure = Figure(figsize=(6, 4), dpi=100)
    canvas = FigureCanvasTkAgg(figure, master=panel)

    def evaluate():
        output.delete("1.0", "end")
        try:
            a, p = paired(*[[float(v) for v in field.get().split(",")] for field in fields])
            figure.clear()
            ax = figure.add_subplot(111)
            if mode.get() == "Regression":
                result = regression_metrics(a, p)
                ax.scatter(a, p)
                lo, hi = min(a.min(), p.min()), max(a.max(), p.max())
                ax.plot([lo, hi], [lo, hi], linestyle="--")
                ax.set(xlabel="Actual", ylabel="Predicted")
            elif mode.get() == "Binary classification":
                result = classification_metrics(a, p)
                matrix = [[result["TN"], result["FP"]], [result["FN"], result["TP"]]]
                ax.imshow(matrix, cmap="Blues")
                for i in range(2):
                    for j in range(2):
                        ax.text(j, i, str(matrix[i][j]), ha="center", va="center")
                ax.set(xlabel="Predicted", ylabel="Actual", xticks=[0, 1], yticks=[0, 1])
            else:
                result = {"ROC AUC": roc_auc(a, p)}
                ax.scatter(a, p)
                ax.set(xlabel="Actual class", ylabel="Score")
            output.insert("end", "\n".join(f"{k}: {v:.6g}" for k, v in result.items()))
            figure.tight_layout()
            canvas.draw()
        except ValueError as error:
            output.insert("end", str(error))

    ttk.Button(panel, text="Evaluate", command=evaluate).pack(fill="x")
    output.pack(fill="x")
    canvas.get_tk_widget().pack(fill="both", expand=True)
    evaluate()
    if parent is None:
        window.mainloop()


if __name__ == "__main__":
    open_ml()
