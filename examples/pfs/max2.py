"""Programming from Specifications, 2nd ed., section 4.1.

The book develops the maximum of two integers with an alternation.  The
Python code is the same case analysis written deterministically.
"""

from program_verification.contracts import ensures


@ensures("result >= a and result >= b and (result == a or result == b)")
def max2(a: int, b: int) -> int:
    if a >= b:
        result = a
    else:
        result = b
    return result
