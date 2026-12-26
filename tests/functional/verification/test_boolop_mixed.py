# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Dict, List, Optional, Set


class C:
    def __init__(self) -> None:
        Ensures(Acc(self.f))
        self.f: int = 1


def and_condition(xs: List[int], b: bool) -> None:
    Requires(Acc(list_pred(xs)))
    if xs and b:
        assert len(xs) > 0
        assert b
    else:
        assert len(xs) == 0 or not b
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert len(xs) == 0


def or_condition(xs: List[int], n: int) -> None:
    Requires(Acc(list_pred(xs)))
    if not (xs or n > 3):
        assert len(xs) == 0
        assert n <= 3


def nested_condition(s: Set[int], d: Dict[int, int], b: bool, c: bool) -> None:
    Requires(Acc(set_pred(s)) and Acc(dict_pred(d)))
    if (s and b) or (d and c):
        assert len(s) > 0 or len(d) > 0
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert len(s) > 0


def conditional_condition(xs: List[int], b: bool, c: bool) -> None:
    Requires(Acc(list_pred(xs)))
    if (xs if c else b) and b:
        assert b
        Assert(Implies(c, len(xs) > 0))


def asserted(xs: List[int], b: bool) -> None:
    Requires(Acc(list_pred(xs)))
    Requires(len(xs) > 0 and b)
    assert xs and b
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert not (xs and b)


def loop(xs: List[int], b: bool) -> None:
    Requires(Acc(list_pred(xs)))
    while xs and b:
        Invariant(Acc(list_pred(xs)))
        xs.pop()
    assert len(xs) == 0 or not b


def value_of_conditional(c: bool) -> None:
    x = (5 if c else 6) or 7
    assert x == (5 if c else 6)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert x == 1


def value_of_nested(xs: List[int], n: int) -> None:
    Requires(Acc(list_pred(xs)) and len(xs) > 0)
    r = (n and 4) or 9
    assert r == (4 if n != 0 else 9)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert r == 1


def value_of_list(xs: List[int]) -> None:
    Requires(Acc(list_pred(xs)))
    r = xs or [1]
    if len(xs) > 0:
        assert r is xs


def permission(c: Optional[C], b: bool) -> None:
    Requires((Acc(c.f) if c is not None else True) and b)
    if c is not None and b:
        c.f = 2


class Cell:
    def __init__(self) -> None:
        Ensures(Acc(self.f))
        self.f: int = 1


def let_permission(c: Cell, b: bool) -> None:
    Requires(Let(3, bool, lambda x: (Acc(c.f) if b else True) and x > 0))
    if b:
        c.f = 2


def let_conditional(c: Cell, b: bool) -> None:
    Requires(Let(3, bool, lambda x: Acc(c.f) if b else True))
    if b:
        c.f = 2


@Pure
def pure_test(n: int, m: int, c: bool) -> bool:
    if (n if c else m) and m > 0:
        return True
    return False


@Pure
def pure_int_test(n: int, m: int) -> int:
    if n or m:
        return 1
    return 0


def pure_tests() -> None:
    assert pure_test(2, 1, True)
    assert not pure_test(0, 1, True)
    assert pure_int_test(0, 5) == 1
    assert pure_int_test(0, 0) == 0
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert pure_int_test(0, 0) == 1
