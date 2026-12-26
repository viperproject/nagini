# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def pair(x: int) -> tuple[int, int]:
    Ensures(Result()[0] == x and Result()[1] == x + 1)
    return x, x + 1


def in_while() -> int:
    Ensures(Result() == 3)
    i = 0
    while i < 3:
        Invariant(i <= 3)
        _ = i
        i += 1
    return i


def unpacked_in_for(xs: list[int]) -> None:
    Requires(Acc(list_pred(xs)))
    b = 0
    for x in xs:
        _, b = pair(x)
        assert b == x + 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert b == 0


def named_wildcard(xs: list[int]) -> int:
    Requires(Acc(list_pred(xs)))
    n = 0
    for _ in xs:
        _, n = pair(n)
    return n
