from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from harness.hoare_check import (
    INPUTS,
    ROOT,
    THEORY,
    check,
    digest,
    replay,
)


class HoareTheory(unittest.TestCase):
    def setUp(self) -> None:
        self.files = {name: (ROOT / name).read_bytes() for name in INPUTS}
        self.db = self.files[THEORY]

    def test_theory_replays_and_records_its_scope(self) -> None:
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(StringIO()):
            root = Path(folder)
            for name, data in self.files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(data)
            check(root)
            evidence = json.loads((root / "build/hoare-evidence.json").read_text())
            self.assertEqual(evidence["artifact_sha256"], digest(self.db))
            self.assertEqual(
                set(evidence["formal_replay"]["targets"]), {"hoare-conseq", "hoare-seq"}
            )
            self.assertIn("not imp-int-v0", evidence["scope"])

    def test_replay_detects_a_damaged_proof(self) -> None:
        needle = b"hoare-conseq $p |- Hoare ( A , R , D ) $=\nvs cv cA wcel "
        replacement = b"hoare-conseq $p |- Hoare ( A , R , D ) $=\nvs cv bogus "
        self.assertIn(needle, self.db)
        with self.assertRaisesRegex(ValueError, "mmverify failed"):
            replay(self.db.replace(needle, replacement))


if __name__ == "__main__":
    unittest.main()
