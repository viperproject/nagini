# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Generic, TypeVar

T = TypeVar('T')


class Box(Generic[T]):
    size = 3
    __slots__ = ('v',)

    def __init__(self, v: T) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v is v)

    @Pure
    def twice(self) -> int:
        return self.size * 2


class IntBox(Box[int]):
    size = 4


class Sub(Box[T], Generic[T]):
    size = 5


def client() -> None:
    b = Box(1)
    assert Box.size == 3 and b.size == 3 and b.twice() == 6
    c = IntBox(2)
    assert IntBox.size == 4 and c.size == 4
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert Box.size == 4


def any_box(b: Box[int]) -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert b.size == 3
