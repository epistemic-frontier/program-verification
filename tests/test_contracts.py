from __future__ import annotations

import unittest

from program_verification.contracts import (
    Contract,
    contract_of,
    ensures,
    invariant,
    requires,
    variant,
)


def _sum_to(n: int) -> int:
    return n * (n + 1) // 2


class ContractSurface(unittest.TestCase):
    def test_decorators_attach_metadata_without_wrapping(self) -> None:
        def identity(n: int) -> int:
            return n

        decorated = requires("n >= 0")(identity)
        decorated = ensures("result == n")(decorated)

        self.assertIs(decorated, identity)
        self.assertEqual(decorated(7), 7)
        self.assertEqual(decorated.__name__, "identity")
        self.assertEqual(
            contract_of(decorated),
            Contract(requires=("n >= 0",), ensures=("result == n",)),
        )

    def test_contract_is_empty_without_decorators(self) -> None:
        def plain(n: int) -> int:
            return n

        self.assertEqual(contract_of(plain), Contract())
        self.assertFalse(hasattr(plain, "__pv_contract__"))

    def test_multiple_clauses_are_all_recorded(self) -> None:
        @requires("n >= 0")
        @requires("n <= 10")
        @ensures("result >= 0")
        def clamped(n: int) -> int:
            return n

        contract = contract_of(clamped)
        self.assertEqual(set(contract.requires), {"n >= 0", "n <= 10"})
        self.assertEqual(contract.ensures, ("result >= 0",))
        self.assertEqual(clamped(3), 3)

    def test_invalid_clause_is_rejected(self) -> None:
        for decorator in (requires, ensures):
            for text in ("", "   ", 3):
                with self.subTest(decorator=decorator.__name__, text=text):
                    with self.assertRaises(ValueError):
                        decorator(text)  # type: ignore[arg-type]
        for marker in (invariant, variant):
            with self.subTest(marker=marker.__name__):
                with self.assertRaises(ValueError):
                    marker("")

    def test_ghost_markers_are_runtime_noops(self) -> None:
        self.assertIsNone(invariant("0 <= i <= n"))
        self.assertIsNone(variant("n - i"))

    def test_sum_to_example(self) -> None:
        @requires("n >= 0")
        @ensures("result == n * (n + 1) // 2")
        def sum_to(n: int) -> int:
            i = 0
            total = 0
            while i < n:
                invariant("0 <= i <= n")
                invariant("total == i * (i + 1) // 2")
                variant("n - i")
                i += 1
                total += i
            return total

        self.assertEqual(
            contract_of(sum_to),
            Contract(
                requires=("n >= 0",),
                ensures=("result == n * (n + 1) // 2",),
            ),
        )
        for n in range(11):
            self.assertEqual(sum_to(n), _sum_to(n))

    def test_non_contract_attribute_is_not_silently_accepted(self) -> None:
        def suspicious(n: int) -> int:
            return n

        setattr(suspicious, "__pv_contract__", "not a contract")
        with self.assertRaises(TypeError):
            contract_of(suspicious)


if __name__ == "__main__":
    unittest.main()
