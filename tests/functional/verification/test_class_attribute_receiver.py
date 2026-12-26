# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import ClassVar


class A:
    size: ClassVar[int] = 16

    def __init__(self, n: int) -> None:
        Ensures(Acc(self.n) and self.n == n)
        self.n: int = n


class B(A):
    size: ClassVar[int] = 8


def make(a: A) -> A:
    Requires(Acc(a.n))
    Ensures(Acc(a.n) and a.n == Old(a.n) + 1)
    a.n += 1
    return a


def constructed() -> None:
    assert A(3).size == 16
    assert B(3).size == 8
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert B(3).size == 16


def called() -> None:
    a = A(0)
    s = make(a).size
    assert a.n == 1


def called_wrong() -> None:
    a = A(0)
    s = make(a).size
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert a.n == 0
