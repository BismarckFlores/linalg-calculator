"""Casos exactos del banco de ejercicios y regresiones de entrada."""

import math
import unittest
from fractions import Fraction

import sympy as sp

from core.linear_algebra import vectors
from core.linear_algebra.handlers.matrix import Matrix
from core.linear_algebra.operations import linear_combination
from core.numerical_methods.bisection import bisect
from core.numerical_methods.regula_falsi import regula_falsi
from core.numerical_methods.newton_raphson import newton_raphson
from core.numerical_methods.secant import secant
from core.numerical_methods.handlers.real_function import RealFunction, RootInputError, read_constant_expression
from desktop.core.math_notation import formula_latex


VECTOR_CASES = (
    (60, ((1, 2, 0), (0, 1, 3), (2, 5, 3)), 2),
    (61, ((1, 0, 2), (0, 1, -1), (2, 1, 3), (1, -1, 0)), 3),
    (62, ((1, 0, 2, -1), (0, 1, 1, 2), (2, 1, 5, 0)), 2),
    (63, ((1, 2, 0, 1), (0, 1, 1, -1), (2, 0, 1, 3), (1, 3, 1, 0)), 3),
    (64, ((1, 0, 1, 2), (0, 1, -1, 1), (2, 1, 0, 3), (1, -1, 2, 0), (3, 0, 1, 4)), 4),
)

MATRIX_CASES = (
    (55, (
        [[1, -2, 3], [0, 4, 5]], [[3, 1, -1], [2, -2, 4]],
    ), (
        ((1, 1), [[4, -1, 2], [2, 2, 9]]),
        ((1, -1), [[-2, -3, 4], [-2, 6, 1]]),
    )),
    (56, (
        [[2, 0], [-1, 3], [4, 2]], [[-3, 5], [2, 1], [0, -4]], [[1, 2], [0, -2], [3, 1]],
    ), (
        ((1, 1, 0), [[-1, 5], [1, 4], [4, -2]]),
        ((1, 0, -1), [[1, -2], [-1, 5], [1, 1]]),
        ((1, 1, 1), [[0, 7], [1, 2], [7, -1]]),
    )),
    (57, (
        [[1, 0, -2, 3], [4, -1, 2, 0]], [[-2, 3, 1, 2], [0, 5, -3, 4]],
    ), (
        ((2, 1), [[0, 3, -3, 8], [8, 3, 1, 4]]),
        ((1, -3), [[7, -9, -5, -3], [4, -16, 11, -12]]),
    )),
    (58, (
        [[1, 2], [0, -1], [3, 4], [-2, 5]], [[2, -3], [4, 1], [-1, 0], [3, 2]],
    ), (
        ((1, 1), [[3, -1], [4, 0], [2, 4], [1, 7]]),
        ((2, -1), [[0, 7], [-4, -3], [7, 8], [-7, 8]]),
    )),
    (59, (
        [[1, 2, 0, -1], [3, -2, 4, 1], [0, 5, -3, 2]],
        [[-1, 0, 2, 3], [2, 1, -1, 0], [4, -2, 1, -3]],
        [[2, 1, -2, 0], [-1, 3, 0, 2], [1, 0, 4, -1]],
    ), (
        ((1, 1, 0), [[0, 2, 2, 2], [5, -1, 3, 1], [4, 3, -2, -1]]),
        ((0, 1, -1), [[-3, -1, 4, 3], [3, -2, -1, -2], [3, -2, -3, -2]]),
        ((1, 1, 1), [[2, 3, 0, 2], [4, 2, 3, 3], [5, 3, 2, -2]]),
    )),
)


class ExamFeatureTests(unittest.TestCase):
    def test_independence_exercises_60_to_64(self):
        for number, data, rank in VECTOR_CASES:
            with self.subTest(exercise=number):
                items = tuple(tuple(Fraction(value) for value in item) for item in data)
                found = vectors.independence(items)
                self.assertEqual(found.rank, rank)
                self.assertFalse(found.independent)
                self.assertIsNotNone(found.weights)
                self.assertTrue(any(found.weights))
                self.assertTrue(all(value.denominator == 1 for value in found.weights))
                self.assertEqual(vectors.linear_sum(found.weights, items), (0,) * len(items[0]))
                self.assertEqual(found.exceeds_dimension, len(items) > len(items[0]))

    def test_independent_zero_and_invalid_sets(self):
        self.assertTrue(vectors.independence(((1, 0), (0, 1))).independent)
        self.assertEqual(vectors.independence(((0, 0),)).weights, (1,))
        for data in ((), ((),), ((1, 2), (1,))):
            with self.subTest(data=data), self.assertRaises(ValueError):
                vectors.independence(data)

    def test_products_norm_and_angles(self):
        u, v = vectors.parse_vector("1/2,1,0"), vectors.parse_vector("0,1,2")
        self.assertEqual(vectors.dot(u, v), 1)
        self.assertEqual(vectors.norm(u), sp.sqrt(5) / 2)
        self.assertEqual(vectors.cross(u, v), (2, -1, Fraction(1, 2)))
        self.assertEqual(vectors.dot(vectors.cross(u, v), u), 0)
        self.assertEqual(vectors.dot(vectors.cross(u, v), v), 0)
        self.assertEqual(vectors.angle((1, 0), (0, 1)).degrees, 90)
        self.assertEqual(vectors.angle((1, 0), (-1, 0)).radians, sp.pi)
        with self.assertRaises(ValueError):
            vectors.angle((0, 0), (1, 0))
        with self.assertRaises(ValueError):
            vectors.cross((1, 2), (3, 4))

    def test_matrix_exercises_55_to_59(self):
        for number, data, operations in MATRIX_CASES:
            matrices = tuple(Matrix(matrix) for matrix in data)
            snapshots = [tuple(tuple(row) for row in matrix.data) for matrix in matrices]
            for weights, expected in operations:
                with self.subTest(exercise=number, weights=weights):
                    self.assertEqual(linear_combination(matrices, weights).data, Matrix(expected).data)
                    self.assertEqual([tuple(tuple(row) for row in matrix.data) for matrix in matrices], snapshots)

    def test_matrix_combination_validation_and_fractions(self):
        self.assertEqual(linear_combination((Matrix([[1, 2]]),), ("1/3",)).data,
                         [[Fraction(1, 3), Fraction(2, 3)]])
        for matrices, weights in (((), ()), ((Matrix([[1]]),), ()),
                                  ((Matrix([[1]]), Matrix([[1, 2]])), (1, 1))):
            with self.assertRaises(ValueError):
                linear_combination(matrices, weights)

    def test_equations_keep_both_sides_and_domains(self):
        cases = (
            ("ln(x)+sen(x)=1.2", "ln(x)+sin(x)-1.2", 2),
            ("sen(x)/ln(x)=1", "sin(x)/ln(x)-1", 2),
            ("e^(1/x)+2x/tan(x)=2", "e^(1/x)+2x/tan(x)-2", 2),
            ("ln(x+1)/(x^2-4)=-0.1", "ln(x+1)/(x^2-4)+0.1", 3),
            ("x=0", "x", 4),
        )
        for equation, reference, x in cases:
            with self.subTest(equation=equation):
                self.assertEqual(RealFunction(equation)(x), RealFunction(reference)(x))
                self.assertIn("=", formula_latex(equation))
        for equation in ("x==2", "x=2=3", "x=", "=2", "sin(x=x)", "x=x.__class__"):
            with self.subTest(equation=equation), self.assertRaises(RootInputError):
                RealFunction(equation)
        with self.assertRaises(RootInputError):
            RealFunction("sen(x)/ln(x)=1")(1)
        with self.assertRaises(RootInputError):
            read_constant_expression("1=2")

    def test_all_root_methods_accept_equations(self):
        results = (
            bisect("x^2=2", 1, 2, "1e-8"),
            regula_falsi("x^2=2", 1, 2, "1e-8"),
            newton_raphson("x^2=2", 1.5, "1e-8"),
            secant("x^2=2", 1, 2, "1e-8"),
        )
        for result in results:
            self.assertTrue(result.converged)
            self.assertAlmostEqual(result.root, math.sqrt(2), places=7)
