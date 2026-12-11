# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from enum import IntEnum
from nagini_contracts.contracts import *
from typing import List, cast


def power_type(i: int, b: bool) -> int:
    Requires(i >= 0)
    x = 2 ** i
    y = b ** i
    return x + y


class Color(IntEnum):
    RED = 1


def power_enum(c: Color, i: int) -> int:
    Requires(i >= 0)
    x = c ** i
    return x


def power_table() -> List[int]:
    return [(2 ** i) - 1 for i in [0, 1, 2]]


def power_negative(i: int) -> int:
    #:: ExpectedOutput(application.precondition:assertion.false)
    return 2 ** i


def power_assign() -> None:
    x = 3
    x **= 2
    assert x == 9
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert x == 6


def pow_two(b: int, e: int) -> None:
    Requires(e >= 0)
    assert pow(3, 2) == 9
    assert pow(b, e) == b ** e
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert pow(2, 3) == 9


def pow_three(y: int, p: int) -> None:
    Requires(p != 0)
    assert pow(3, 2, 5) == 4
    assert pow(-3, 3, 5) == 3
    assert pow(3, 2, -5) == -1
    assert pow(y, 2, p) == y * y % p
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert pow(3, 3, 5) == 3


@Pure
def pow_pure(b: int, e: int) -> int:
    Requires(e >= 0)
    return pow(b, e, 7)


def pow_pure_client() -> None:
    assert pow_pure(3, 2) == 2


def pow_zero_modulus(b: int) -> None:
    #:: ExpectedOutput(application.precondition:assertion.false)
    x = pow(b, 2, 0)


def pow_inverse(d: int, p: int) -> None:
    Requires(p > 1)
    #:: ExpectedOutput(application.precondition:assertion.false)
    x = pow(d, -1, p)


class Shadowing:
    @staticmethod
    def pow(a: int, b: int) -> int:
        Ensures(Result() == a + b)
        return a + b

    @staticmethod
    def len(xs: List[int]) -> int:
        Ensures(Result() == 42)
        return 42

    @staticmethod
    def cast(t: object, x: object) -> int:
        Ensures(Result() == 42)
        return 42

    def builtins(self, o: object) -> None:
        Requires(isinstance(o, int))
        # In a method, a bare name is not looked up in the class.
        assert pow(2, 3) == 8
        assert len([1]) == 1
        assert cast(int, o) == o
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert len([1]) == 42
