"""Exact rational Gauss-Jordan elimination with an educational trace."""

from fractions import Fraction


def solve(matrix, rhs):
    if not matrix or not matrix[0] or len(matrix) != len(rhs):
        raise ValueError("Invalid matrix dimensions.")
    n = len(matrix[0])
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix rows must have equal length.")
    a = [[Fraction(str(v)) for v in row] + [Fraction(str(b))]
         for row, b in zip(matrix, rhs)]
    steps = []
    pivots = []
    r = 0
    for c in range(n):
        p = next((i for i in range(r, len(a)) if a[i][c]), None)
        if p is None:
            continue
        if p != r:
            a[r], a[p] = a[p], a[r]
            steps.append(f"R{r+1} ↔ R{p+1}")
        scale = a[r][c]
        a[r] = [v / scale for v in a[r]]
        steps.append(f"R{r+1} / ({scale})")
        for i in range(len(a)):
            if i != r and a[i][c]:
                factor = a[i][c]
                a[i] = [x - factor * y for x, y in zip(a[i], a[r])]
                steps.append(f"R{i+1} - ({factor}) R{r+1}")
        pivots.append(c)
        r += 1
        if r == len(a):
            break
    inconsistent = any(not any(row[:-1]) and row[-1] for row in a)
    status = "inconsistent" if inconsistent else "unique" if len(pivots) == n else "infinite"
    solution = [a[i][-1] for i in range(n)] if status == "unique" else None
    return {"status": status, "rank": len(pivots), "rref": a,
            "solution": solution, "steps": steps}
