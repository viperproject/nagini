# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Optional

from nagini_contracts.contracts import *


class A:
    @staticmethod
    def plus(n: int, m: int = 10 ** 2) -> int:
        Ensures(Result() == n + m)
        return n + m

    @staticmethod
    def upto(n: int, right: Optional[int] = None) -> int:
        Ensures(Result() == (n if right is None else right))
        if right is None:
            return n
        return A.upto(n, right)

    @Pure
    @staticmethod
    def double(n: int = 4) -> int:
        return n * 2

    @staticmethod
    def same(n: int = 1) -> int:
        Ensures(Result() == n)
        return n

    @staticmethod
    def other(n: int = 1) -> int:
        Ensures(Result() == n)
        return n


class B(A):
    @staticmethod
    def same(n: int = 1) -> int:
        Ensures(Result() == n)
        return n

    @staticmethod
    #:: ExpectedOutput(assert.failed:assertion.false)
    def other(n: int = 2) -> int:
        Ensures(Result() == n)
        return n


def through_class() -> None:
    assert A.plus(1) == 101
    assert A.plus(1, 2) == 3
    assert A.plus(m=5, n=1) == 6
    assert A.upto(3) == 3
    assert A.upto(3, 4) == 4
    assert A.double() == 8


def through_object() -> None:
    assert A().plus(1) == 101


def inherited() -> None:
    assert B.plus(1) == 101
    assert B.same() == 1


def fail() -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert A.plus(1) == 100
