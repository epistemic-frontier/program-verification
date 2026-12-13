"""Recompute the pinned example's obligation, audit both frames and replay all proofs."""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path

from skfd.proof import TheoremSlice
from skfd.verifier.axiom_audit import audit_release, policy_labels

from program_verification.boolean import translate

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "examples/both.py"
THEORY = "proofs/set-logic.mm"
AXIOMS = "harness/policy/axioms.policy"
EXPORTS = "harness/policy/exports.policy"
TARGETS = ("pybothvc", "hseq")
INPUTS = (
    SOURCE,
    THEORY,
    AXIOMS,
    EXPORTS,
    "proofs/pybothvc.rpn",
    "proofs/hseq.mm",
    "program_verification/boolean.py",
    "harness/cases.toml",
    "harness/check.py",
    "uv.lock",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def assemble(files: dict[str, bytes]) -> bytes:
    cases = tomllib.loads(files["harness/cases.toml"].decode())
    if cases.get("theory") != {"sha256": digest(files[THEORY])}:
        raise ValueError("theory digest mismatch")
    if cases.get("pybothvc") != {
        "source": SOURCE,
        "sha256": digest(files[SOURCE]),
        "semantics": "boolean-copy-v1",
        "contract": "exact-bool-conjunction-v1",
    }:
        raise ValueError("source or contract mismatch for pybothvc")
    if set(cases) != {"theory", *TARGETS} or cases.get("hseq") != {
        "contract": "normal-relational-composition-v1"
    }:
        raise ValueError("unexpected task inventory or hseq contract")

    claim = translate(files[SOURCE].decode()).obligation()
    proof = files["proofs/pybothvc.rpn"].decode("ascii")
    if not proof.strip() or "$" in proof:
        raise ValueError("pybothvc requires proof labels only")
    branch = f"${{\n  pybothvc $p {claim} $=\n{proof}\n  $.\n$}}\n"
    return b"\n".join((files[THEORY], branch.encode(), files["proofs/hseq.mm"]))


def audit(data: bytes, files: dict[str, bytes]) -> None:
    expected = files[EXPORTS].decode()
    if policy_labels(expected) != frozenset(TARGETS):
        raise ValueError("both expected theorem frames are required")
    counts = audit_release(
        data.decode(),
        files[AXIOMS].decode(),
        expected_exports=expected,
        forbidden_dependencies={"pybothvc": ["hseq"], "hseq": ["pybothvc"]},
    )
    if counts.axioms != 21 or counts.exports != 2:
        raise ValueError("unexpected number of axiom or export frames")


def replay(data: bytes) -> dict[str, dict[str, str]]:
    # Invoke the installed verifier in a separate interpreter on the entire database.
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / "examples.mm"
        db.write_bytes(data)
        proc = subprocess.run(
            [sys.executable, "-I", "-m", "skfd.verifier.mmverify", str(db)],
            text=True,
            capture_output=True,
            timeout=60,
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
    record = out / "evidence.json"
    artifact = out / "examples.mm"
    # No previous run should appear to attest to a failed rebuild.
    record.unlink(missing_ok=True)
    artifact.unlink(missing_ok=True)
    files = {name: (root / name).read_bytes() for name in INPUTS}
    data = assemble(files)
    audit(data, files)
    targets = replay(data)
    evidence = {
        "schema": "program-verification/replay-v1",
        "inputs_sha256": {key: digest(value) for key, value in files.items()},
        "artifact_sha256": digest(data),
        "python": platform.python_version(),
        "proof_scaffold": version("proof-scaffold"),
        "formal_replay": {"verifier": "mmverify", "targets": targets},
        "translation_soundness": "open",
        "program_correctness": "not_certified",
    }
    artifact.write_bytes(data)
    record.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"mmverify passed for {', '.join(targets)} and dependencies")
    print(f"build/examples.mm  SHA-256 {digest(data)}")
    print("Translation soundness remains open. No program-level certification.")


if __name__ == "__main__":
    try:
        check()
    except (OSError, ValueError, SyntaxError, subprocess.TimeoutExpired) as error:
        sys.exit(f"replay failed: {error}")
