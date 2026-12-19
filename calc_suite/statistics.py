"""Descriptive statistics and simple linear regression."""

import numpy as np
from scipy import stats


def data(values):
    result = np.asarray(values, dtype=float)
    if result.ndim != 1 or result.size < 2 or not np.isfinite(result).all():
        raise ValueError("Enter at least two finite observations.")
    return result


def describe(values):
    x = data(values)
    return {
        "count": x.size, "mean": np.mean(x), "median": np.median(x),
        "sample_variance": np.var(x, ddof=1), "sample_std": np.std(x, ddof=1),
        "minimum": np.min(x), "maximum": np.max(x),
        "q1": np.percentile(x, 25), "q3": np.percentile(x, 75),
    }


def regression(x, y):
    x, y = data(x), data(y)
    if x.size != y.size or np.ptp(x) == 0:
        raise ValueError("Paired observations and varying x values are required.")
    fit = stats.linregress(x, y)
    return {"slope": fit.slope, "intercept": fit.intercept,
            "r_squared": fit.rvalue**2, "p_value": fit.pvalue}
