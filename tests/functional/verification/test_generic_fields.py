# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Generic, List, Tuple, TypeVar
from nagini_contracts.contracts import *

V = TypeVar('V')


class Bag(Generic[V]):
    def __init__(self, xs: Tuple[V, ...], ys: List[V]) -> None:
        self.xs = xs
        self.ys = ys
        Ensures(Acc(self.xs) and self.xs is xs and Acc(self.ys) and self.ys is ys)

    @Pure
    def items(self) -> Tuple[V, ...]:
        Requires(Acc(self.xs))
        return self.xs


def make() -> Bag[int]:
    return Bag((1, 2, 3), [4])


def list_field(b: Bag[int]) -> int:
    Requires(Acc(b.ys) and Acc(list_pred(b.ys)) and len(b.ys) > 0)
    ys = b.ys
    return ys[0] + 1


def tuple_field(b: Bag[int]) -> None:
    Requires(Acc(b.xs) and len(b.xs) == 3)
    t = b.xs
    assert len(t) == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(t) == 1


def tuple_result(b: Bag[int]) -> None:
    Requires(Acc(b.xs) and len(b.xs) == 3)
    assert len(b.items()) == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(b.items()) == 1


def unpack(b: Bag[int]) -> int:
    Requires(Acc(b.xs) and len(b.xs) == 2)
    x, y = b.items()
    return x + y


def join(c: bool, t: Tuple[int, ...], u: Tuple[int]) -> None:
    Requires(len(t) == 3)
    x = t if c else u
    assert c or len(x) == 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(x) == 1
