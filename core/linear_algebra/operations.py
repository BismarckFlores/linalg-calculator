"""Combinaciones lineales exactas de matrices."""

from collections.abc import Sequence

from ..scalar import NumberLike, to_scalar
from .handlers.matrix import Matrix


def linear_combination(matrices: Sequence[Matrix], weights: Sequence[NumberLike]) -> Matrix:
    """Suma matrices del mismo tamaño multiplicadas por sus escalares."""
    if not matrices or len(matrices) != len(weights):
        raise ValueError("Escribe una matriz por cada escalar de la combinación.")
    rows, columns = matrices[0].size()
    if rows == 0 or columns == 0:
        raise ValueError("Las matrices deben tener al menos una fila y una columna.")
    result = Matrix.zero(rows, columns)
    for matrix, weight in zip(matrices, weights):
        if matrix.size() != (rows, columns):
            raise ValueError("Las matrices de la combinación deben tener las mismas dimensiones.")
        result = result + matrix * to_scalar(weight)
    return result
