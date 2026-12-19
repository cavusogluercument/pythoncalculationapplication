"""Symbolic algebra over real-valued x."""

import sympy as sp

from .calculus import X, parse


def calculate(operation, expression):
    if operation == "Solve equation":
        parts = expression.split("=")
        if len(parts) == 1:
            parts.append("0")
        if len(parts) != 2:
            raise ValueError("Enter one equation.")
        return sp.solveset(parse(parts[0]) - parse(parts[1]), X, domain=sp.S.Reals)
    expr = parse(expression)
    methods = {"Factor": sp.factor, "Expand": sp.expand, "Simplify": sp.simplify,
               "Partial fractions": lambda value: sp.apart(value, X)}
    if operation not in methods:
        raise ValueError("Unknown algebra operation.")
    return methods[operation](expr)
