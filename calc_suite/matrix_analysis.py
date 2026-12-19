"""Exact matrix decompositions and spectral analysis built on SymPy."""

from fractions import Fraction

import sympy as sp


def _matrix(values):
    if not values or not values[0] or any(len(row) != len(values[0]) for row in values):
        raise ValueError("Matrix must be non-empty and rectangular.")
    if len(values) > 10 or len(values[0]) > 10:
        raise ValueError("Matrix dimensions are limited to 10 × 10.")
    try:
        return sp.Matrix([[sp.Rational(str(Fraction(str(value)))) for value in row] for row in values])
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError("Enter valid finite rational numbers.") from error


def lu_decomposition(values):
    matrix = _matrix(values)
    if matrix.rows != matrix.cols:
        raise ValueError("LU decomposition requires a square matrix.")
    lower, upper, permutation = matrix.LUdecomposition()
    return permutation, lower, upper


def qr_decomposition(values):
    matrix = _matrix(values)
    if matrix.rows < matrix.cols:
        raise ValueError("QR decomposition requires rows ≥ columns.")
    q, r = matrix.QRdecomposition()
    return q, r


def eigen_analysis(values):
    matrix = _matrix(values)
    if matrix.rows != matrix.cols:
        raise ValueError("Eigenvalue analysis requires a square matrix.")
    eigenvalues = matrix.eigenvals()
    eigenvectors = matrix.eigenvects()
    return eigenvalues, eigenvectors


def matrix_rank(values):
    return _matrix(values).rank()


def trace(values):
    matrix = _matrix(values)
    if matrix.rows != matrix.cols:
        raise ValueError("Trace requires a square matrix.")
    return matrix.trace()
