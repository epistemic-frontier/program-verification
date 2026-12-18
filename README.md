# Program Verification

[中文](README.zh.md) · [Semantics](docs/semantics.md) · [Harness](harness/README.md) · [Research tasks](harness/tasks.md)

What connects a program to a checkable proof of its specification? We start with a small fragment of Python and record the exact source, contract, execution model and proof obligations for each example.

This project consumes [ProofScaffold](https://github.com/epistemic-frontier/proof-scaffold). It owns program semantics, translation and the evidence for claims about code. ProofScaffold supplies proof construction and checking tools. [Project 031](https://github.com/epistemic-frontier/proof-scaffold/pull/101) describes the proposed division of responsibility.

## Try the example

From a clean checkout with Python 3.11+ and uv, run

```sh
uv run --locked python -m harness.check
uv run --locked python -m unittest discover -s tests -v
```

The first command installs the locked ProofScaffold 0.0.15 if necessary. It reads [both.py](examples/both.py) as data, recomputes its verification condition, audits the axiom and theorem contracts, and runs mmverify on the complete database. No sibling checkout or patched registry is needed.

```python
def both(x: bool, y: bool) -> bool:
    r = x
    if r:
        r = y
    return r
```

The two arguments must be exact built-in booleans. The desired result is their conjunction. Changing the second assignment to `r = x` breaks it on `(True, False)`. The old proof remains valid for the old formula. The harness rejects using it for the edited program, even if the source digest is updated.

## What the results mean

| Evidence | Scope |
|---|---|
| `pybothvc` | A Metamath proof of the Boolean formula generated for this one example. |
| [`hseq`](proofs/hseq.mm) | A separate first-order inference for composing two normal execution relations, with two premises and two variable restrictions. |
| Finite comparison | 54 function bodies × four inputs. The model and Python agree in 216 cases. Four bodies compute conjunction. |
| Open | General translation soundness, exception freedom, termination and correctness of arbitrary Python programs. |

A successful run writes `build/examples.mm` and `build/evidence.json`. Keep the receipt with its matching bytes. This is a single-verifier replay. It grants neither a ProofScaffold release verdict nor program certification.

The current design note for the next step, a Hoare layer over a small core language, is [docs/hoare-layer.md](docs/hoare-layer.md).

The first small examples adapted from Morgan's *Programming from Specifications* are in [examples/pfs](examples/pfs/README.md).

The first machine-checked Hoare rules are a ProofScaffold unit in [proofs/hoare](proofs/hoare/README.md) that depends on `metamath-logic`; verify it with `uv run --locked skfd verify proofs/hoare/hoare.mm --require metamath-logic --require metamath-prelude --level 1`.

[Proof sources and attribution](proofs/README.md) explain the fixed set.mm dependencies. [AGENTS.md](AGENTS.md) is the starting point for contributors working with agents.
