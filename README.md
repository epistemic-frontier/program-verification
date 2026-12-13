# Program Verification

We study what it takes to connect a program to a checkable proof of its specification. The first subject is a small, explicitly defined fragment of Python. A program claim must identify the source, contract, execution model and proof obligations it covers.

This is an independent consumer of [ProofScaffold](https://github.com/epistemic-frontier/proof-scaffold). [Project 031](https://github.com/epistemic-frontier/proof-scaffold/pull/101) describes the proposed division of responsibility. ProofScaffold supplies proof engineering tools. This project owns program semantics, translation and the evidence needed to make claims about code.
