"""Programming from Specifications, 2nd ed., chapter 7.

The chapter develops an integer square-root program using the invariant
r^2 <= s < q^2 and the variant q - r.  This is the code reached at the end of
that development (the book leaves writing it out as exercise 7.2).
"""

from program_verification.contracts import ensures, invariant, requires, variant


@requires("s >= 0")
@ensures("result * result <= s and s < (result + 1) * (result + 1)")
def isqrt(s: int) -> int:
    r = 0
    q = s + 1
    while r + 1 != q:
        invariant("r >= 0 and r < q and r * r <= s and s < q * q")
        variant("q - r")
        p = (q + r) // 2
        if s < p * p:
            q = p
        else:
            r = p
    return r
