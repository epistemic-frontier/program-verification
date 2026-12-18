"""Programming from Specifications, 2nd ed., exercise 4.1.

The book refines x := abs y to an alternation.  This version returns the
absolute value instead of assigning it to an in-out variable.
"""

from program_verification.contracts import ensures


@ensures("result >= 0 and (result == y or result == -y)")
def absolute(y: int) -> int:
    if y < 0:
        result = -y
    else:
        result = y
    return result
