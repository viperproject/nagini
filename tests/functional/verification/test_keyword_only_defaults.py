# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


@Pure
def f(start: int = 5, *, stop: int = 7) -> int:
    return start + stop


@Pure
def g(a: int, b: int = 1, *, c: int, d: int = 4) -> int:
    return a + b + c + d


class C:
    @Pure
    def m(self, x: int = 2, *, y: int = 3) -> int:
        return x * y


def client() -> None:
    assert f() == 12
    assert f(1) == 8
    assert f(stop=0) == 5
    assert g(0, c=0) == 5
    assert g(0, 0, c=0) == 4
    assert C().m() == 6
    assert C().m(y=1) == 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert f(1) == 6
