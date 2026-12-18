# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


#:: ExpectedOutput(unsupported:positional-only parameters)
def f(a: int, /, b: int = 0) -> int:
    return a + b
