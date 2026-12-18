# Proof sources

The two targets were first constructed with ProofBuilder and [metamath-logic at 334e54b](https://github.com/epistemic-frontier/metamath-logic/tree/334e54b745ba54dab89e76ec1a59f8530cd923cc). Their proof steps were adapted and checked on the standard set.mm declarations. This checkout keeps the resulting inputs in that syntax. The original authoring experiment used a temporary registry extension. Replay here uses only the locked ProofScaffold distribution and the files below.

| Input | Role |
|---|---|
| [set-logic.mm](set-logic.mm) | Fixed theory input with 212 dependency proofs and 21 declarations of type `$a`, including syntax and definitions. |
| [pybothvc.rpn](pybothvc.rpn) | Reverse Polish proof labels. The harness computes the statement from the program. |
| [hseq.mm](hseq.mm) | A scoped first-order proof with two essential hypotheses and two distinct-variable restrictions. |

Standard [wex](https://us.metamath.org/mpeuni/wex.html) binds a `setvar`. The original logic build used a `wff` placeholder for this binder and different punctuation for `if-`. For these two proofs the binder maps to `vx`, floating labels have their standard names and `if-` uses parentheses and commas. Replay checks both proofs under these standard declarations. There is no general conversion claim.

## Upstream and reproduction

The dependency fragment comes from the Metamath contributors' [set.mm](https://github.com/metamath/set.mm/blob/4117c0ced28d4395f52d6f28021dbd4e7ee37e20/set.mm), dedicated to the public domain under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The source SHA-256 is `32a75a33dc781e89c03878a0965294b71a408a632d3dfc958e435f27deaa1767`.

For the initial extraction the set.mm prefix through the closing block of `exlimdv` was used, with file-split marker comments removed. Append the two targets, run `VERIFY PROOF *`, then `WRITE SOURCE probe.mm /EXTRACT pybothvc,hseq`. Keep the dependencies preceding the two appended targets, remove comments and unused rendering declarations, and restore the provenance header. The initial extraction used [metamath-exe at 580b4bd](https://github.com/metamath/metamath-exe/tree/580b4bd5ae6f2a0d746398b0033cddccba1b418b). The exact imported bytes are pinned in [cases.toml](../harness/cases.toml).

To independently check a newly built artifact, run the following from the repository root with the Metamath executable installed.

```sh
uv run --locked python -m harness.check
metamath 'read "build/examples.mm"' 'verify proof *' 'show trace_back hseq /axioms' 'exit'
```

Inspect the full diagnostics. The tested C verifier can print a completion message after a proof error. Do not accept output containing an error. The two declaration-only policy files in [harness/policy](../harness/policy) are for auditing, never part of the database.

## Hoare relation layer · 2026-12-18

[hoare/](hoare/README.md) is a ProofScaffold native unit that depends on
`metamath-logic` and `metamath-prelude`; it no longer contains a copy of set.mm
logic. It adds only the `Hoare` syntax, `df-hoare`, `hoare-conseq`,
`hoare-seq` and the helper `hseq`:

```text
Hoare ( s , t , ph , ps , ch ) ≡ ∀s ∀t. ( ( ph /\ ps ) → ch )
∀s(ph → ps), ∀t(th → ta), Hoare(s,t,ps,ch,th)  ⊢  Hoare(s,t,ph,ch,ta)
Hoare(s,w,ph,ps,ch), Hoare(w,t,ch,th,ta)  ⊢  Hoare(s,t,ph, E. w (ps /\ th), ta)
```

This is a pure first-order Hoare layer: state variables are ordinary setvars
and predicates are wff variables, so composition is an existential wff rather
than set-theoretic relation composition. Verify it from the repository root:

```sh
uv run --locked skfd verify proofs/hoare/hoare.mm \
  --require metamath-logic --require metamath-prelude --level 1
```

The dependency is pinned to the `metamath-logic` v0.0.8 export fix
(`48ccda16249f124c78a096028dac5fc6269d6137`), which exposes predicate theorem
labels such as `sp` and `exlimdv` to downstream builders. These rules are still
not tied to the `imp-int-v0` state or execution relation in
`program_verification/imp.py`.

## Initial replay · 2026-12-13

With CPython 3.12.16 and ProofScaffold 0.0.15, the initial `build/examples.mm` had SHA-256
`2aea67409430a52f15ab602fbec5ca580eb1790c8afbcbfc20347f9dd2e5cf7d`.
The local run checked 214 proofs with mmverify and the C verifier above. Both also checked the
two new declarations appended to the pinned original prefix instead of the extracted fragment.
Both rejected a changed branch conclusion with the old proof and each of the two deletions of a
required variable restriction. The automated replay runs mmverify alone. This is an initial
self-review, with general translation soundness still open.
