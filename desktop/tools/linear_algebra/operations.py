"""Combinaciones, productos y transpuestas de matrices."""

from core.linear_algebra.operations import linear_combination
from core.scalar import to_scalar
from ui.presentation import render_linear_sum
from desktop.core.forms import Result, ToolPage
from desktop.core.math_input import MathInput
from desktop.core.widgets import SegmentedControl, Stepper, label

from .core.inputs import MatrixInput
from .core.results import matrix_text


def operations_page() -> ToolPage:
    operation = SegmentedControl("Combinar", "Multiplicar", "Transponer")
    operation.setAccessibleName("Operación matricial")
    matrices = (
        MatrixInput("1;2\n3;4", "Matriz A"),
        MatrixInput("5;6\n7;8", "Matriz B"),
        MatrixInput("0;0\n0;0", "Matriz C"),
    )
    count_label = label("Cantidad de matrices", "caption")
    count = Stepper("Cantidad de matrices", 1, 3, 2)
    weights = tuple(MathInput("1", f"Multiplicador de {name}", "number") for name in ("A", "B", "C"))
    formula = label("", "heading")
    syncing = False

    def update_formula() -> None:
        index = operation.currentIndex()
        if index != 0:
            formula.setText("R = A × B" if index == 1 else "R = Aᵀ")
            return
        try:
            factors = tuple(to_scalar(field.value()) for field in weights[:count.value()])
        except ValueError:
            formula.clear()
            return
        formula.setText("R = " + render_linear_sum(factors, ("A", "B", "C")[:count.value()]))

    def sync_dimensions(source) -> None:
        nonlocal syncing
        if syncing or operation.currentIndex() != 0:
            return
        try:
            matrix = source.matrix()
        except ValueError:
            return
        syncing = True
        try:
            for target in matrices[:count.value()]:
                if target is not source:
                    target.rows.setValue(matrix.rows)
                    target.cols.setValue(matrix.cols)
        finally:
            syncing = False

    def show_fields() -> None:
        index = operation.currentIndex()
        combination = index == 0
        active = (count.value(), 2, 1)[index]
        count.setVisible(combination)
        count_label.setVisible(combination)
        for i, (matrix, weight) in enumerate(zip(matrices, weights)):
            matrix.setVisible(i < active)
            weight.setVisible(combination and i < active)
        sync_dimensions(matrices[0])
        update_formula()

    def calculate() -> Result:
        index = operation.currentIndex()
        a = matrices[0].matrix()
        active = (count.value(), 2, 1)[index]
        inputs = tuple(field.matrix() for field in matrices[:active])
        if index == 0:
            factors = tuple(to_scalar(field.value()) for field in weights[:active])
            result = linear_combination(inputs, factors)
        elif index == 1:
            result = a * inputs[1]
        else:
            result = a.transpose()
        steps = []
        verified = True
        for i in range(result.rows):
            for j in range(result.cols):
                if index == 0:
                    products = tuple(factor * matrix.data[i][j] for factor, matrix in zip(factors, inputs))
                    expression = " + ".join(
                        f"({factor})({matrix.data[i][j]})" for factor, matrix in zip(factors, inputs)
                    )
                    value = sum(products)
                elif index == 1:
                    products = tuple(a.data[i][k] * inputs[1].data[k][j] for k in range(a.cols))
                    expression = " + ".join(
                        f"({a.data[i][k]})({inputs[1].data[k][j]})" for k in range(a.cols)
                    )
                    value = sum(products)
                else:
                    value = a.data[j][i]
                    expression = f"a_{j + 1}{i + 1}"
                verified = verified and value == result.data[i][j]
                steps.append(f"Entrada ({i + 1}, {j + 1})\nr_{i + 1}{j + 1} = {expression} = {result.data[i][j]}")
        return Result(
            matrix_text(result), steps=tuple(steps), title=f"Resultado  {formula.text()}",
            badge=f"Dimensión: {result.rows} × {result.cols}",
            sections=("La comprobación entrada por entrada se cumple." if verified else "La comprobación falló.",),
        )

    page = ToolPage(
        "⊞", "Operaciones Matriciales", "Combina matrices, calcula su producto o encuentra la transpuesta.",
        [count_label, count, (weights[0], weights[1], weights[2]), formula, matrices],
        "Calcular", calculate, above=(label("Operación", "caption"), operation), after=("Comprobación",),
    )
    operation.currentIndexChanged.connect(show_fields)
    count.valueChanged.connect(show_fields)
    for weight in weights:
        weight.changed.connect(update_formula)
    for matrix in matrices:
        matrix.changed.connect(lambda source=matrix: sync_dimensions(source))
    show_fields()
    return page
