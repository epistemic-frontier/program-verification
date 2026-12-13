from __future__ import annotations

import unittest
from collections.abc import Callable
from itertools import product

from harness.check import ROOT, SOURCE
from program_verification.boolean import SIGNATURE, Paths, translate


class BooleanModel(unittest.TestCase):
    source = (ROOT / SOURCE).read_text()

    def test_four_inputs_and_mutant(self) -> None:
        good = translate(self.source)
        self.assertEqual(good, Paths("ph", "ps", "ph"))
        wrong = translate(self.source.replace("r = y", "r = x"))
        bad = []
        for x, y in product((False, True), repeat=2):
            self.assertIs(good.result(x, y), x and y)
            if wrong.result(x, y) is not (x and y):
                bad.append((x, y))
        self.assertEqual(bad, [(True, False)])
        self.assertNotEqual(good.obligation(), wrong.obligation())

    def test_accept_exact_bools_only(self) -> None:
        with self.assertRaises(TypeError):
            translate(self.source).result(1, False)
        with self.assertRaises(TypeError):
            translate(self.source).result(False, 0)

    def test_reject_unsupported_constructs(self) -> None:
        for statement in ("x = y", "r = f(y)", "r = y.attr", "r = 0", "r = z", "r = not x"):
            with self.subTest(statement=statement), self.assertRaises(ValueError):
                translate(self.source.replace("r = y", statement))
        for source in (
            "@wrap\n" + self.source,
            self.source + "\nother()\n",
            self.source.replace("if r:", "while r:"),
            self.source.replace("if r:", "if read():"),
            self.source.replace("return r", "else:\n        r = x\n    return r"),
            self.source.replace("x: bool", "x: int"),
        ):
            with self.subTest(source=source), self.assertRaises(ValueError):
                translate(source)

    def test_all_54_bodies_on_four_inputs(self) -> None:
        # Execute only functions constructed here from a closed vocabulary.
        names = ("x", "y", "r")
        checks = matches = 0
        for a, b, c, d in product(("x", "y"), names, names, names):
            source = f"{SIGNATURE}\n    r = {a}\n    if {b}:\n        r = {c}\n    return {d}\n"
            paths = translate(source)
            scope: dict[str, Callable[[bool, bool], bool]] = {}
            exec(compile(source, "<finite>", "exec", dont_inherit=True), {"bool": bool}, scope)
            meets_spec = True
            for x, y in product((False, True), repeat=2):
                expected = scope["both"](x, y)
                self.assertIs(paths.result(x, y), expected, (source, x, y))
                meets_spec &= expected is (x and y)
                checks += 1
            matches += meets_spec
        self.assertEqual((checks, matches), (216, 4))
