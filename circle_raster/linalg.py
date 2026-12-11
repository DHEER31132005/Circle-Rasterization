"""Small dense linear algebra routines needed by the curve fitting code.

Only the standard library is used. The matrices here are at most 5 x 5, so a
simple Gaussian elimination is both adequate and easy to verify.
"""

from typing import List, Optional, Sequence

from . import config


def solve(matrix: Sequence[Sequence[float]], vector: Sequence[float]) -> Optional[List[float]]:
    """Solve matrix * x = vector by Gaussian elimination with partial pivoting.

    Returns None when the matrix is singular (within tolerance), which for the
    fitting code means the input points do not determine a unique solution.
    """
    size = len(vector)
    augmented = [list(row) + [value] for row, value in zip(matrix, vector)]

    for col in range(size):
        pivot_row = max(range(col, size), key=lambda r: abs(augmented[r][col]))
        if abs(augmented[pivot_row][col]) < config.TOLERANCE:
            return None
        augmented[col], augmented[pivot_row] = augmented[pivot_row], augmented[col]
        pivot = augmented[col][col]
        for row in range(col + 1, size):
            factor = augmented[row][col] / pivot
            for k in range(col, size + 1):
                augmented[row][k] -= factor * augmented[col][k]

    solution = [0.0] * size
    for row in range(size - 1, -1, -1):
        tail = sum(augmented[row][k] * solution[k] for k in range(row + 1, size))
        solution[row] = (augmented[row][size] - tail) / augmented[row][row]
    return solution


def least_squares(rows: Sequence[Sequence[float]], targets: Sequence[float]) -> Optional[List[float]]:
    """Solve the least-squares problem rows * x ~= targets via the normal equations.

    Returns None when the normal equations are singular.
    """
    width = len(rows[0])
    normal = [[0.0] * width for _ in range(width)]
    normal_rhs = [0.0] * width
    for row, target in zip(rows, targets):
        for i in range(width):
            normal_rhs[i] += row[i] * target
            for j in range(width):
                normal[i][j] += row[i] * row[j]
    return solve(normal, normal_rhs)
