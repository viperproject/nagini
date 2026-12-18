# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def g(t: object) -> bool:
    return True


def f() -> None:
    #:: ExpectedOutput(unsupported:a parameterized generic type as a value)
    assert g(list[int])
