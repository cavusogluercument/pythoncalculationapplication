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
    trace = [{"operation": "Initial augmented matrix", "matrix": [row.copy() for row in a]}]
    pivots = []
    r = 0
    for c in range(n):
        p = next((i for i in range(r, len(a)) if a[i][c]), None)
        if p is None:
            continue
        if p != r:
            a[r], a[p] = a[p], a[r]
            steps.append(f"R{r+1} ↔ R{p+1}")
            trace.append({"operation": steps[-1] + " (swap pivot row)", "matrix": [row.copy() for row in a]})
        scale = a[r][c]
        a[r] = [v / scale for v in a[r]]
        steps.append(f"R{r+1} / ({scale})")
        trace.append({"operation": f"Normalize pivot row R{r+1} by {scale}", "matrix": [row.copy() for row in a]})
        for i in range(len(a)):
            if i != r and a[i][c]:
                factor = a[i][c]
                a[i] = [x - factor * y for x, y in zip(a[i], a[r])]
                steps.append(f"R{i+1} - ({factor}) R{r+1}")
                trace.append({"operation": f"Eliminate column {c+1}: R{i+1} - ({factor}) R{r+1}", "matrix": [row.copy() for row in a]})
        pivots.append(c)
        r += 1
        if r == len(a):
            break
    inconsistent = any(not any(row[:-1]) and row[-1] for row in a)
    status = "inconsistent" if inconsistent else "unique" if len(pivots) == n else "infinite"
    solution = [a[i][-1] for i in range(n)] if status == "unique" else None
    return {"status": status, "rank": len(pivots), "rref": a,
            "solution": solution, "steps": steps, "trace": trace}


def determinant(matrix):
    """Compute an exact determinant using elimination."""
    n = len(matrix)
    if not n or any(len(row) != n for row in matrix):
        raise ValueError("A square matrix is required.")
    a = [[Fraction(str(v)) for v in row] for row in matrix]
    det = Fraction(1)
    for c in range(n):
        p = next((i for i in range(c, n) if a[i][c]), None)
        if p is None:
            return Fraction(0)
        if p != c:
            a[c], a[p] = a[p], a[c]
            det = -det
        pivot = a[c][c]
        det *= pivot
        for i in range(c + 1, n):
            factor = a[i][c] / pivot
            a[i] = [x - factor * y for x, y in zip(a[i], a[c])]
    return det


def cramer(matrix, rhs):
    """Solve a nonsingular square system by Cramer's rule."""
    det = determinant(matrix)
    if len(rhs) != len(matrix) or not det:
        raise ValueError("Cramer's rule requires a nonsingular square system.")
    return [
        determinant([[rhs[i] if j == c else v for j, v in enumerate(row)]
                     for i, row in enumerate(matrix)]) / det
        for c in range(len(matrix))
    ]


def inverse(matrix):
    """Return an exact inverse of a nonsingular square matrix."""
    if not determinant(matrix):
        raise ValueError("Matrix is singular.")
    n = len(matrix)
    columns = [solve(matrix, [int(i == j) for i in range(n)])["solution"]
               for j in range(n)]
    return [list(row) for row in zip(*columns)]
