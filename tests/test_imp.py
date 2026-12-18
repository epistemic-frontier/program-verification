from __future__ import annotations

import math
import unittest
from itertools import product
from pathlib import Path

from program_verification import imp
from program_verification.frontend import (
    ImpFunction,
    translate_function,
    verification_condition,
)

ROOT = Path(__file__).resolve().parents[1]


def _example(name: str, source_file: str) -> ImpFunction:
    source = (ROOT / "examples" / "pfs" / source_file).read_text()
    return translate_function(source, name)


class IntCore(unittest.TestCase):
    def test_reference_execution_and_step_limit(self) -> None:
        loop = imp.While(
            imp.Compare("==", imp.IntVar("x"), imp.IntConst(0)),
            (),
            None,
            imp.Skip(),
        )
        with self.assertRaises(imp.ExecutionLimitExceeded):
            imp.execute(loop, {"x": 0}, step_limit=5)

    def test_vc_rejects_loop_without_invariant(self) -> None:
        loop = imp.While(
            imp.Compare("<", imp.IntVar("x"), imp.IntConst(3)),
            (),
            None,
            imp.Assign("x", imp.IntBinary("+", imp.IntVar("x"), imp.IntConst(1))),
        )
        with self.assertRaises(ValueError):
            imp.vc(loop, imp.Compare("==", imp.IntVar("x"), imp.IntConst(3)))

    def test_format_round_trip_is_only_for_display(self) -> None:
        expression = imp.Compare(
            ">=",
            imp.IntBinary("+", imp.IntVar("x"), imp.IntConst(1)),
            imp.IntConst(0),
        )
        self.assertEqual(imp.format_bool(expression), "((x + 1) >= 0)")


class FrontendAndVC(unittest.TestCase):
    def test_parses_book_examples(self) -> None:
        cases = [
            ("max2", "max2.py", ("a", "b")),
            ("absolute", "absolute.py", ("y",)),
            ("factorial", "factorial.py", ("n",)),
            ("isqrt", "square_root.py", ("s",)),
        ]
        for name, source_file, parameters in cases:
            with self.subTest(name=name):
                function = _example(name, source_file)
                self.assertEqual(function.parameters, parameters)
                self.assertIsNotNone(verification_condition(function))

    def test_max2_vc_on_finite_inputs(self) -> None:
        function = _example("max2", "max2.py")
        condition = verification_condition(function)
        for a, b in product(range(-10, 11), repeat=2):
            self.assertTrue(imp.evaluate_bool(condition, {"a": a, "b": b}), (a, b))
            self.assertEqual(
                imp.execute(function.body, {"a": a, "b": b})["result"], max(a, b)
            )

    def test_absolute_vc_on_finite_inputs(self) -> None:
        function = _example("absolute", "absolute.py")
        condition = verification_condition(function)
        for y in range(-30, 31):
            self.assertTrue(imp.evaluate_bool(condition, {"y": y}), y)
            self.assertEqual(imp.execute(function.body, {"y": y})["result"], abs(y))

    def test_factorial_vc_on_finite_inputs(self) -> None:
        function = _example("factorial", "factorial.py")
        condition = verification_condition(function)
        for n in range(11):
            self.assertTrue(imp.evaluate_bool(condition, {"n": n}), n)
            self.assertEqual(
                imp.execute(function.body, {"n": n})["result"], math.factorial(n)
            )

    def test_isqrt_vc_on_finite_inputs(self) -> None:
        function = _example("isqrt", "square_root.py")
        condition = verification_condition(function)
        for s in range(301):
            self.assertTrue(imp.evaluate_bool(condition, {"s": s}), s)
            self.assertEqual(imp.execute(function.body, {"s": s})["result"], math.isqrt(s))

    def test_vc_detects_a_mutated_branch(self) -> None:
        source = (ROOT / "examples" / "pfs" / "max2.py").read_text()
        broken = translate_function(source.replace("result = a", "result = b"), "max2")
        condition = verification_condition(broken)
        self.assertFalse(imp.evaluate_bool(condition, {"a": 1, "b": 0}))

    def test_parser_requires_a_loop_invariant(self) -> None:
        source = (ROOT / "examples" / "pfs" / "square_root.py").read_text()
        without_invariant = source.replace(
            '        invariant("r >= 0 and r < q and r * r <= s and s < q * q")\n', ""
        )
        self.assertNotEqual(without_invariant, source)
        with self.assertRaisesRegex(ValueError, "at least one invariant"):
            translate_function(without_invariant, "isqrt")


if __name__ == "__main__":
    unittest.main()
