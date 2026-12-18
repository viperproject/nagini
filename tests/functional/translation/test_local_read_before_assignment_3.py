# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class Box:
    pass


def f() -> None:
    i = 0
    while i < 2:
        Invariant(0 <= i and i <= 2)
        if i == 0:
            #:: ExpectedOutput(unsupported:call of a value that is not a function; method or class; e.g. a parameter of type Callable)
            b = Box()
        try:
            pass
        except Exception as Box:
            pass
        i += 1
