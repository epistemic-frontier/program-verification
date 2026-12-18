"""Replay the first relation-level Hoare rules: consequence and sequence.

The extracted ``proofs/hoare.mm`` contains the set.mm dependencies needed for
the definition of ``Hoare`` and the theorem ``hoare-conseq``.  The two policy
files are declaration-only manifests and are never part of the database.
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path

from skfd.proof import TheoremSlice
from skfd.verifier.axiom_audit import audit_release

ROOT = Path(__file__).resolve().parents[1]
THEORY = "proofs/hoare.mm"
AXIOMS = "harness/policy/hoare.axioms.policy"
EXPORTS = "harness/policy/hoare.exports.policy"
TARGETS = ("hoare-conseq", "hoare-seq")
INPUTS = (THEORY, AXIOMS, EXPORTS, "harness/hoare_check.py")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def replay(data: bytes) -> dict[str, dict[str, str]]:
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / "hoare.mm"
        db.write_bytes(data)
        proc = subprocess.run(
            [sys.executable, "-I", "-m", "skfd.verifier.mmverify", str(db)],
            text=True,
            capture_output=True,
            timeout=120,
        )
        if proc.returncode:
            raise ValueError("mmverify failed\n" + (proc.stdout + proc.stderr)[-1200:])
    verified = digest(data)
    return {
        label: asdict(TheoremSlice.from_verified(data, label, verified_sha256=verified).anchors)
        for label in TARGETS
    }


def check(root: Path = ROOT) -> None:
    out = root / "build"
    out.mkdir(exist_ok=True)
    record = out / "hoare-evidence.json"
    artifact = out / "hoare.mm"
    record.unlink(missing_ok=True)
    artifact.unlink(missing_ok=True)
    files = {name: (root / name).read_bytes() for name in INPUTS}
    data = files[THEORY]
    counts = audit_release(
        data.decode(),
        files[AXIOMS].decode(),
        expected_exports=files[EXPORTS].decode(),
    )
    if counts.axioms != 71 or counts.exports != 2:
        raise ValueError("unexpected number of axiom or export frames")
    targets = replay(data)
    evidence = {
        "schema": "program-verification/hoare-replay-v1",
        "inputs_sha256": {key: digest(value) for key, value in files.items()},
        "artifact_sha256": digest(data),
        "python": platform.python_version(),
        "proof_scaffold": version("proof-scaffold"),
        "formal_replay": {"verifier": "mmverify", "targets": targets},
        "scope": "relation-level Hoare rules over set.mm; not imp-int-v0 semantics",
    }
    artifact.write_bytes(data)
    record.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"mmverify passed for {', '.join(targets)} and dependencies")
    print(f"build/hoare.mm  SHA-256 {digest(data)}")
    print("Relation-level Hoare rules only; imp-int-v0 semantics remain open.")


if __name__ == "__main__":
    try:
        check()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(f"replay failed: {error}")
