# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Generic, TypeVar
from nagini_contracts.contracts import *

T = TypeVar('T')
U = TypeVar('U')


class Box(Generic[U]):
    def __init__(self, v: U) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v is v)


class Sub(Box[T]):
    def get(self) -> T:
        Requires(Acc(self.v))
        Ensures(Acc(self.v) and Result() is self.v)
        return self.v


def client(s: Sub[int]) -> int:
    Requires(Acc(s.v))
    return s.get() + 1


def make() -> None:
    s = Sub(5)
    assert isinstance(s.get(), int)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(s.get(), str)
