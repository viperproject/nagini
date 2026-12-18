# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass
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


@dataclass
class Record(Base):
    W: ClassVar[int] = 5
    n: int


class Late:
    V: ClassVar[int]


def set_late(x: int) -> None:
    #:: ExpectedOutput(assignment.failed:insufficient.permission)
    Late.V = x


def use() -> None:
    s = Sub(2)
    assert s.n == 16 and s.width() == 8 and Sub.W == 8
    o = Other()
    assert o.width() == 3
    r = Record(1)
    assert Record.W == 5 and r.width() == 5 and r.n == 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert s.width() == 3


def no_value(b: Base) -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert b.width() == 8


def inherited(m: Mid) -> None:
    Requires(type(m) == Mid)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert m.W == 8
