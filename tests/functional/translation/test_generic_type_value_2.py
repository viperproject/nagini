# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *

IntList = list[int]


def f() -> None:
    xs = [1]
    #:: ExpectedOutput(unsupported:a parameterized generic type as a value)
    assert type(xs) == IntList
