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


def compare(x, y, method):
    x, y = data(x), data(y)
    if method in ("Pearson correlation", "Spearman correlation"):
        if x.size != y.size or np.ptp(x) == 0 or np.ptp(y) == 0:
            raise ValueError("Correlation requires paired, nonconstant observations.")
        result = stats.pearsonr(x, y) if method == "Pearson correlation" else stats.spearmanr(x, y)
    elif method == "Welch t-test":
        result = stats.ttest_ind(x, y, equal_var=False)
    elif method == "Paired t-test":
        if x.size != y.size:
            raise ValueError("Paired samples must have equal lengths.")
        result = stats.ttest_rel(x, y)
    else:
        raise ValueError("Unknown statistical method.")
    return {"statistic": float(result.statistic), "p_value": float(result.pvalue)}


def normality(values):
    x = data(values)
    if not 3 <= x.size <= 5000 or np.ptp(x) == 0:
        raise ValueError("Shapiro-Wilk requires 3–5000 nonconstant observations.")
    result = stats.shapiro(x)
    return {"statistic": result.statistic, "p_value": result.pvalue}


def mean_interval(values, confidence=0.95):
    x = data(values)
    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between zero and one.")
    mean = np.mean(x)
    margin = stats.t.ppf((1+confidence)/2, x.size-1)*stats.sem(x)
    return {"mean": mean, "lower": mean-margin, "upper": mean+margin}


def anova(groups):
    samples = [data(group) for group in groups]
    if len(samples) < 2:
        raise ValueError("Enter at least two groups.")
    result = stats.f_oneway(*samples)
    return {"statistic": result.statistic, "p_value": result.pvalue}
