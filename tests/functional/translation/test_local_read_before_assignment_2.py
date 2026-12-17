# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def f() -> None:
    i = 0
    while i < 2:
        Invariant(0 <= i and i <= 2)
        if i == 1:
            #:: ExpectedOutput(unsupported:call of a value that is not a function; method or class; e.g. a parameter of type Callable)
            for x in range(3):
                pass
        range = 4
        i += 1
