import sympy as sp

from calc_suite.algebra import calculate
from calc_suite.calculus import X


def test_solve():
    assert calculate("Solve equation", "x^2-5*x+6=0") == sp.FiniteSet(2, 3)


def test_factor():
    assert calculate("Factor", "x^2-1") == (X-1)*(X+1)


def test_expand():
    assert calculate("Expand", "(x+1)^2") == X**2+2*X+1


def test_no_real_roots():
    assert calculate("Solve equation", "x^2+1=0") == sp.S.EmptySet
