"""Programming from Specifications, 2nd ed., exercise 5.3.

The book writes a loop invariant as f * n! = F, where F is the original value
of n!.  Here n is kept unchanged and i counts down; ``fact`` in the
specification strings denotes the mathematical factorial.
"""

from program_verification.contracts import ensures, invariant, requires, variant


@requires("n >= 0")
@ensures("result == fact(n)")
def factorial(n: int) -> int:
    f = 1
    i = n
    while i > 0:
        invariant("f * fact(i) == fact(n)")
        variant("i")
        f *= i
        i -= 1
    return f
