# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class Num:
    def __pow__(self, e: int, m: int = 0) -> int:
        return 7


def f(v: Num) -> int:
    #:: ExpectedOutput(unsupported:pow() with a modulus of operands other than ints)
    return pow(v, 2, 5)
