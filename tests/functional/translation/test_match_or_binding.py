# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def bound_in_alternatives(a: int, b: int) -> int:
    match a, b:  #:: ExpectedOutput(unsupported:names bound in this pattern)
        case (0, x) | (x, 0):
            return x
    return 0
