# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import ClassVar
from nagini_contracts.contracts import *


class Base:
    W: ClassVar[int]

    def width(self) -> int:
        Ensures(Result() == self.W)
        return self.W


class Mid(Base):
    def __init__(self, k: int) -> None:
        self.n = k * self.W
        Ensures(Acc(self.n) and self.n == k * self.W)


class Sub(Mid):
    W: ClassVar[int] = 8


class Other(Base):
    W: ClassVar[int] = 3


def use() -> None:
    s = Sub(2)
    assert s.n == 16 and s.width() == 8 and Sub.W == 8
    o = Other()
    assert o.width() == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert s.width() == 3


def no_value(b: Base) -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert b.width() == 8


def inherited(m: Mid) -> None:
    Requires(type(m) == Mid)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert m.W == 8
