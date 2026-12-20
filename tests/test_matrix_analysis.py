import pytest
import sympy as sp

from calc_suite.matrix_analysis import (
    eigen_analysis,
    lu_decomposition,
    matrix_rank,
    qr_decomposition,
    trace,
)


def test_lu_reconstructs_matrix():
    p, lower, upper = lu_decomposition([[2, 1], [4, 3]])
    original = sp.Matrix([[2, 1], [4, 3]])
    permutation = sp.eye(2).permute_rows(p)
    assert permutation * original == lower * upper


def test_qr_reconstructs_matrix():
    q, r = qr_decomposition([[1, 1], [1, 0], [0, 1]])
    original = sp.Matrix([[1, 1], [1, 0], [0, 1]])
    assert q * r == original
    assert sp.simplify(q.T * q) == sp.eye(2)


def test_eigenvalues():
    values, vectors = eigen_analysis([[2, 0], [0, 3]])
    assert values == {sp.Integer(2): 1, sp.Integer(3): 1}
    assert len(vectors) == 2


def test_rank_trace():
    assert matrix_rank([[1, 2], [2, 4]]) == 1
    assert trace([[1, 2], [3, 4]]) == 5


def test_square_matrix_validation():
    with pytest.raises(ValueError):
        eigen_analysis([[1, 2, 3], [4, 5, 6]])
