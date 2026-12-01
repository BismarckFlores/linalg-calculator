"""Presentación de independencia y productos vectoriales."""

import sympy as sp

from core.linear_algebra import vectors
from core.linear_algebra.handlers.matrix import Matrix
from core.scalar import Scalar
from desktop.core.forms import Result
from ui.presentation import render_linear_sum, render_system, subscript

from .results import matrix_steps, matrix_text


def independence_result(generators) -> Result:
    found = vectors.independence(generators)
    count, dimension = len(generators), len(generators[0])
    names = [f"α{subscript(i)}" for i in range(1, count + 1)]
    symbols = [f"v{subscript(i)}" for i in range(1, count + 1)]
    setup = [
        " + ".join(f"{name}·{symbol}" for name, symbol in zip(names, symbols)) + " = 0",
        render_system(found.augmented, count, names),
    ]
    if found.exceeds_dimension:
        setup.append(f"{count} vectores en ℝ^{dimension}: k > n implica dependencia lineal.")
    verdict = "Linealmente independientes" if found.independent else "Linealmente dependientes"
    parts = [f"rango(A) = {found.rank} · vectores = {count} · dimensión = {dimension}"]
    check = []
    if found.weights is None:
        parts.append("La única solución del sistema homogéneo es α₁ = ··· = αₖ = 0.")
    else:
        weights = found.weights
        parts.extend((
            "Existe una solución no trivial del sistema homogéneo.",
            f"({', '.join(names)}) = ({', '.join(map(str, weights))})",
            render_linear_sum(weights, symbols) + " = 0",
        ))
        total = vectors.linear_sum(weights, found.vectors)
        check.extend(("Comprobación de la relación", matrix_text(Matrix.column_vector(total))))
        for i, components in enumerate(zip(*found.vectors), 1):
            terms = " + ".join(f"({weight})({entry})" for weight, entry in zip(weights, components))
            check.append(f"Componente {i}: {terms} = {total[i - 1]}")
        isolated = max(i for i, weight in enumerate(weights) if weight)
        others = [i for i in range(count) if i != isolated]
        coefficients = tuple(-weights[i] / weights[isolated] for i in others)
        if others:
            reconstructed = vectors.linear_sum(coefficients, [generators[i] for i in others])
        else:
            reconstructed = (Scalar(0),) * dimension
        parts.append(
            f"{symbols[isolated]} = " + render_linear_sum(coefficients, [symbols[i] for i in others])
        )
        check.extend((
            "Comprobación del despeje",
            f"{symbols[isolated]} = ({', '.join(map(str, reconstructed))})",
            "La combinación reproduce el vector." if reconstructed == generators[isolated] else "La comprobación falló.",
        ))
    return Result(
        "\n".join(parts), steps=matrix_steps(found.reduction.log),
        sections=("\n".join(setup), "", "\n".join(check)), title=verdict,
    )


def product_result(index: int, u, v=None) -> Result:
    if index == 5:
        value = vectors.dot(u, v)
        terms = " + ".join(f"({a})({b})" for a, b in zip(u, v))
        return Result(f"u · v = {value}", sections=("", f"u · v = {terms} = {value}"),
                      latex=(rf"u\cdot v = {sp.latex(sp.Rational(value))}",))
    if index == 6:
        value = vectors.norm(u)
        terms = " + ".join(f"({entry})²" for entry in u)
        return Result(f"‖u‖ = {value}", sections=("", f"‖u‖² = {terms} = {vectors.dot(u, u)}"),
                      latex=(rf"\lVert u\rVert = {sp.latex(value)}",))
    if index == 7:
        value = vectors.cross(u, v)
        formulas = ((1, 2, 2, 1), (2, 0, 0, 2), (0, 1, 1, 0))
        details = "\n".join(
            f"Componente {i}: ({u[a]})({v[b]}) − ({u[c]})({v[d]}) = {entry}"
            for i, ((a, b, c, d), entry) in enumerate(zip(formulas, value), 1)
        )
        rows = [r"\mathbf{i}&\mathbf{j}&\mathbf{k}"]
        rows.extend("&".join(sp.latex(sp.Rational(entry)) for entry in vector) for vector in (u, v))
        determinant = r"u\times v=\begin{vmatrix}" + r"\\".join(rows) + r"\end{vmatrix}"
        return Result(
            "u × v = (" + ", ".join(map(str, value)) + ")", sections=("", details),
            latex=(determinant, r"u\times v=" + sp.latex(sp.Matrix([list(value)]))),
        )
    value = vectors.angle(u, v)
    return Result(
        f"cos(θ) = {value.cosine}\nθ = {value.radians} rad\nθ = {value.degrees} grados",
        sections=("", f"u · v = {vectors.dot(u, v)}\n‖u‖ = {vectors.norm(u)}\n‖v‖ = {vectors.norm(v)}"),
        latex=(
            rf"\cos\theta=\frac{{u\cdot v}}{{\lVert u\rVert\lVert v\rVert}}={sp.latex(value.cosine)}",
            rf"\theta={sp.latex(value.radians)}\;\mathrm{{rad}}\approx {sp.latex(sp.N(value.radians, 10))}\;\mathrm{{rad}}",
            rf"\theta={sp.latex(value.degrees)}^\circ\approx {sp.latex(sp.N(value.degrees, 10))}^\circ",
        ),
    )
