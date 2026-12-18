from __future__ import annotations

import math
import unittest

from examples.pfs.absolute import absolute
from examples.pfs.factorial import factorial
from examples.pfs.max2 import max2
from examples.pfs.square_root import isqrt
from program_verification.contracts import contract_of


class ProgrammingFromSpecificationsExamples(unittest.TestCase):
    def test_max2(self) -> None:
        self.assertEqual(
            contract_of(max2).ensures,
            ("result >= a and result >= b and (result == a or result == b)",),
        )
        for a in range(-16, 17):
            for b in range(-16, 17):
                result = max2(a, b)
                self.assertGreaterEqual(result, a)
                self.assertGreaterEqual(result, b)
                self.assertIn(result, (a, b))

    def test_absolute(self) -> None:
        self.assertEqual(
            contract_of(absolute).ensures,
            ("result >= 0 and (result == y or result == -y)",),
        )
        for y in range(-50, 51):
            result = absolute(y)
            self.assertEqual(result, abs(y))

    def test_factorial(self) -> None:
        self.assertEqual(contract_of(factorial).requires, ("n >= 0",))
        self.assertEqual(contract_of(factorial).ensures, ("result == fact(n)",))
        for n in range(13):
            self.assertEqual(factorial(n), math.factorial(n))

    def test_isqrt(self) -> None:
        self.assertEqual(contract_of(isqrt).requires, ("s >= 0",))
        self.assertEqual(
            contract_of(isqrt).ensures,
            ("result * result <= s and s < (result + 1) * (result + 1)",),
        )
        for s in range(2001):
            result = isqrt(s)
            self.assertEqual(result, math.isqrt(s))
            self.assertLessEqual(result * result, s)
            self.assertLess(s, (result + 1) * (result + 1))


if __name__ == "__main__":
    unittest.main()
