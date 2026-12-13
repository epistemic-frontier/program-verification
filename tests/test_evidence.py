from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from skfd.verifier.axiom_audit import AuditError

from harness.check import (
    EXPORTS,
    INPUTS,
    ROOT,
    SOURCE,
    THEORY,
    assemble,
    audit,
    check,
    digest,
    replay,
)


class Evidence(unittest.TestCase):
    def setUp(self) -> None:
        self.files = {path: (ROOT / path).read_bytes() for path in INPUTS}
        self.db = assemble(self.files)

    def test_source_must_match_and_repinning_is_insufficient(self) -> None:
        before = self.files[SOURCE]
        after = before.replace(b"r = y", b"r = x")
        self.files[SOURCE] = after
        with self.assertRaisesRegex(ValueError, "source or contract"):
            assemble(self.files)
        cases = "harness/cases.toml"
        self.files[cases] = self.files[cases].replace(
            digest(before).encode(), digest(after).encode()
        )
        changed = assemble(self.files)
        with self.assertRaisesRegex(AuditError, "changed theorem export frame: pybothvc"):
            audit(changed, self.files)
        with self.assertRaisesRegex(ValueError, "mmverify failed"):
            replay(changed)

    def test_theory_and_contract_are_bound(self) -> None:
        with self.assertRaisesRegex(ValueError, "theory digest"):
            assemble({**self.files, THEORY: self.files[THEORY] + b"\n"})
        cases = "harness/cases.toml"
        self.files[cases] = self.files[cases].replace(b"conjunction", b"disjunction")
        with self.assertRaisesRegex(ValueError, "source or contract"):
            assemble(self.files)

    def test_both_distinct_variable_conditions_are_necessary(self) -> None:
        for requirement in (b"$d ph x $.", b"$d ta x $."):
            with self.subTest(requirement=requirement):
                mutated = self.db.replace(requirement, b"")
                with self.assertRaisesRegex(AuditError, "changed theorem export frame: hseq"):
                    audit(mutated, self.files)
                with self.assertRaisesRegex(ValueError, "disjoint violation"):
                    replay(mutated)

    def test_no_extra_axiom_or_missing_obligation(self) -> None:
        with self.assertRaisesRegex(AuditError, "unapproved axiom"):
            audit(self.db + b"shortcut $a |- ph $.\n", self.files)
        with self.assertRaisesRegex(AuditError, "missing theorem export: hseq"):
            audit(self.db.removesuffix(self.files["proofs/hseq.mm"]), self.files)
        with self.assertRaisesRegex(ValueError, "both expected"):
            audit(self.db, {**self.files, EXPORTS: b""})

    def test_replay_detects_damage_even_if_contracts_match(self) -> None:
        mutated = self.db.replace(b"expl exlimdv imp", b"expl exlimdv")
        audit(mutated, self.files)
        with self.assertRaisesRegex(ValueError, "mmverify failed"):
            replay(mutated)

    def test_no_incomplete_or_injected_branch_proof(self) -> None:
        with self.assertRaisesRegex(AuditError, "incomplete proof"):
            audit(assemble({**self.files, "proofs/pybothvc.rpn": b"?"}), self.files)
        with self.assertRaisesRegex(ValueError, "labels only"):
            assemble({**self.files, "proofs/pybothvc.rpn": b"$. shortcut $a |- ph $."})

    def test_reproducible_replay_and_failed_run_invalidation(self) -> None:
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(StringIO()):
            root = Path(folder)
            for name, data in self.files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(data)
            record = root / "build/evidence.json"
            artifact = root / "build/examples.mm"
            check(root)
            first = record.read_bytes()
            check(root)
            self.assertEqual(first, record.read_bytes())
            result = json.loads(first)
            self.assertEqual(result["artifact_sha256"], digest(artifact.read_bytes()))
            self.assertEqual(result["program_correctness"], "not_certified")
            self.assertEqual(result["translation_soundness"], "open")
            self.assertEqual(set(result["formal_replay"]["targets"]), {"pybothvc", "hseq"})
            (root / SOURCE).write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "source or contract"):
                check(root)
            self.assertFalse(record.exists())
            self.assertFalse(artifact.exists())
