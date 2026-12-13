# Working in Program Verification

Start with [the overview](README.md), [the task list](harness/tasks.md) and
[the evidence rules](harness/README.md). For the initial cases, read
[the semantics](docs/semantics.md) before editing a proof.

1. Choose a task and state the precise claim, assumptions, expected failure and intended evidence. Record changes of scope in the task list.
2. Keep program semantics and translation in `program_verification/`, proof inputs in `proofs/` and independent expectations in `harness/`. Treat source under study as data. The finite tests generate their own fixtures from a fixed vocabulary.
3. Preserve the original counterexample when fixing a failure. Review any change to a digest, axiom, exported contract or supported language separately from the proposed proof. Explain the reason and the effect on existing claims.
4. Run both commands below from the checkout root. Keep generated outputs under `build/`. Do not patch another repository or its runtime registries to make a downstream example pass.
5. Report revision, commands, outcomes, remaining assumptions and the next unresolved obligation. Identify actual authors and reviewers. A solo check is a self-review.

```sh
uv run --locked python -m unittest discover -s tests -v
uv run --locked python -m harness.check
```

A passing proof replay establishes the listed formal statements. It does not promote evidence to a verified translator or a certified Python program. Escalate generic proof-engineering failures with a small, language-independent reproduction following [Project 031](https://github.com/epistemic-frontier/proof-scaffold/pull/101).
