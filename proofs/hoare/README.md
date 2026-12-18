# metamath-hoare

A first-order Hoare layer built as a ProofScaffold native unit.  It depends on
[`metamath-logic`](https://github.com/epistemic-frontier/metamath-logic) for
the propositional/predicate calculus, syntax and proof machinery; it does not
carry a copied set.mm closure.

The unit adds the `Hoare` syntax and these items:

```text
Hoare ( P , R , Q )  ≡  ∀s ∀t. ( P(s) ∧ R(s,t) ) → Q(t)

A ⊆ B   C ⊆ D   Hoare ( B , R , C )  ⊢  Hoare ( A , R , D )
Hoare ( s , w , ph , ps , ch )   Hoare ( w , t , ch , th , ta )
    ⊢  Hoare ( s , t , ph , E. w ( ps /\ th ) , ta )
```

In this first-order version the predicates are ordinary wff variables with a
named state variable (`s`, `t`, `w`), so composition is represented by the
wff `E. w ( ps /\ th )` and the consequence rule is phrased with universally
quantified implications `A. s ( ph -> ps )`.  No set-theory primitives are
needed.  `hseq` is an
auxiliary first-order lemma, and `hoare-conseq` / `hoare-seq` are the two
checked Hoare rules.

## Check it from the repository root

From `program-verification/`:

```sh
uv run --locked skfd verify proofs/hoare/hoare.mm \
  --require metamath-logic --require metamath-prelude --level 1
```

To treat it as an installed proof unit:

```sh
uv run --locked skfd install proofs/hoare --name metamath-hoare
uv run --locked skfd verify metamath-hoare --level 1
```

The project pins `metamath-logic` at the v0.0.8 export-fix commit
`48ccda16249f124c78a096028dac5fc6269d6137`: that branch exports the predicate
theorem labels (for example `sp`, `exlimdv`) needed by this unit.
