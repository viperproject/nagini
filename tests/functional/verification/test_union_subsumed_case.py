# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Generic, List, Optional, Tuple, Type, TypeVar, Union
from nagini_contracts.contracts import *

T = TypeVar('T')


def item(t: Tuple[Optional[object], ...]) -> None:
    Requires(len(t) > 0)
    x = t[0]
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def wider_item(t: Tuple[Union[bool, int], ...]) -> None:
    Requires(len(t) > 0)
    x = t[0]
    assert isinstance(x, int)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def of_union() -> None:
    a: Union[List[int], Tuple[()], Tuple[int, int]] = ()
    r = tuple(a)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def types_of(xs: List[Optional[object]]) -> None:
    Requires(list_pred(xs))
    ts = [type(x) for x in xs]
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def copy_nested(xs: List[List[Optional[object]]]) -> None:
    Requires(list_pred(xs) and len(xs) > 0)
    Requires(list_pred(xs[0]) and len(xs[0]) > 0)
    ys: List[List[object]] = list(xs)
    b = ys[0]
    c = b[0]
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


class Box(Generic[T]):
    def __init__(self, c: Type[T]) -> None:
        self.c = c
        Ensures(Acc(self.c) and self.c is c)


def via_field(b: Box[Optional[object]]) -> None:
    Requires(Acc(b.c))
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False
