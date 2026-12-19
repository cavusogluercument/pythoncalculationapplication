import pytest

from calc_suite.ml_metrics import classification_metrics, regression_metrics, roc_auc


def test_regression():
    result = regression_metrics([1, 2, 3], [1, 2, 3])
    assert result["R2"] == 1
    assert result["RMSE"] == 0


def test_classification():
    result = classification_metrics([0, 0, 1, 1], [0, 1, 0, 1])
    assert result["F1"] == pytest.approx(0.5)


def test_auc():
    assert roc_auc([0, 1], [0.1, 0.9]) == 1
    assert roc_auc([0, 1], [0.5, 0.5]) == 0.5
