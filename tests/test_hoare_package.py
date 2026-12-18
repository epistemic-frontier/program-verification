from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HoarePackage(unittest.TestCase):
    def test_manifest_declares_logic_dependency(self) -> None:
        manifest = (ROOT / "proofs/hoare/pyproject.toml").read_text()
        self.assertIn('entry = "hoare.mm"', manifest)
        self.assertIn('build-dependencies = ["metamath-logic", "metamath-prelude"]', manifest)

    def test_unit_verifies_against_metamath_logic(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "skfd.cli",
                "verify",
                "proofs/hoare/hoare.mm",
                "--require",
                "metamath-logic",
                "--require",
                "metamath-prelude",
                "--level",
                "1",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=300,
        )
        self.assertEqual(
            result.returncode,
            0,
            (result.stdout + result.stderr)[-2000:],
        )


if __name__ == "__main__":
    unittest.main()
