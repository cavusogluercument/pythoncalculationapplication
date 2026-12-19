"""Regression and binary classification evaluation."""

import numpy as np
from scipy.stats import rankdata


def paired(actual, predicted):
    a, p = np.asarray(actual, dtype=float), np.asarray(predicted, dtype=float)
    if a.ndim != 1 or a.shape != p.shape or not a.size:
        raise ValueError("Enter equal-length nonempty vectors.")
    if not np.isfinite(a).all() or not np.isfinite(p).all():
        raise ValueError("Values must be finite.")
    return a, p


def regression_metrics(actual, predicted):
    a, p = paired(actual, predicted)
    mse = np.mean((a-p)**2)
    total = np.sum((a-a.mean())**2)
    return {"MAE": np.mean(np.abs(a-p)), "MSE": mse, "RMSE": np.sqrt(mse),
            "R2": 1-np.sum((a-p)**2)/total if total else float("nan")}


def classification_metrics(actual, predicted):
    a, p = paired(actual, predicted)
    if not np.isin(a, [0, 1]).all() or not np.isin(p, [0, 1]).all():
        raise ValueError("Binary labels must be 0 or 1.")
    tp = int(np.sum((a == 1) & (p == 1)))
    tn = int(np.sum((a == 0) & (p == 0)))
    fp = int(np.sum((a == 0) & (p == 1)))
    fn = int(np.sum((a == 1) & (p == 0)))
    return {"TP": tp, "TN": tn, "FP": fp, "FN": fn,
            "accuracy": (tp+tn)/len(a),
            "precision": tp/(tp+fp) if tp+fp else float("nan"),
            "recall": tp/(tp+fn) if tp+fn else float("nan"),
            "F1": 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else float("nan")}


def roc_auc(actual, scores):
    a, s = paired(actual, scores)
    if not np.isin(a, [0, 1]).all() or len(np.unique(a)) != 2:
        raise ValueError("ROC AUC requires both binary classes.")
    positives = int(np.sum(a == 1))
    negatives = len(a)-positives
    return (rankdata(s)[a == 1].sum()-positives*(positives+1)/2)/(positives*negatives)
