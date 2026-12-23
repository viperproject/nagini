# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

# Integer // and % must use Python's floor semantics, not Viper's Euclidean ones.

from nagini_contracts.contracts import *


def literals() -> None:
    Assert(7 // 2 == 3 and 7 % 2 == 1)
    Assert(-7 // 2 == -4 and -7 % 2 == 1)
    Assert(7 // -2 == -4 and 7 % -2 == -1)
    Assert(-7 // -2 == 3 and -7 % -2 == -1)
    Assert(6 // -2 == -3 and 6 % -2 == 0)
    Assert(-6 // -2 == 3 and -6 % -2 == 0)
    Assert(-6 // 2 == -3 and -6 % 2 == 0)
    Assert(1 // -5 == -1 and 1 % -5 == -4)


def floordiv_euclidean_fail() -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(7 // -2 == -3)


def mod_euclidean_fail() -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(7 % -2 == 1)


def params(a: int, b: int) -> int:
    Requires(a == 7 and b == -2)
    Ensures(Result() == -4)
    Ensures(a % b == -1)
    return a // b


def params_fail(a: int, b: int) -> int:
    Requires(a == 7 and b == -2)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 1)
    return a % b


def neg_dividend(a: int, b: int) -> None:
    Requires(a == -7 and b == -2)
    Assert(a // b == 3 and a % b == -1)


def exact(a: int, b: int) -> None:
    Requires(b < 0 and a == 3 * b)
    Assert(a // b == 3 and a % b == 0)


def augmented() -> None:
    x = 7
    x //= -2
    y = 7
    y %= -2
    Assert(x == -4 and y == -1)


def bools() -> None:
    Assert(True // -2 == -1 and True % -2 == -1)


@Pure
def pure_floordiv(a: int, b: int) -> int:
    Requires(b != 0)
    return a // b


@Pure
def pure_mod(a: int, b: int) -> int:
    Requires(b != 0)
    return a % b


def pure_client() -> None:
    Assert(pure_floordiv(7, -2) == -4 and pure_mod(7, -2) == -1)


def identity(a: int, b: int) -> None:
    Requires(b != 0)
    Assert(a == (a // b) * b + a % b)


def sign(a: int, b: int) -> None:
    Requires(b != 0)
    Assert(Implies(b > 0, 0 <= a % b and a % b < b))
    Assert(Implies(b < 0, b < a % b and a % b <= 0))


def zero_divisor(a: int, b: int) -> int:
    #:: ExpectedOutput(application.precondition:assertion.false)
    return a // b


def zero_divisor_mod(a: int, b: int) -> int:
    #:: ExpectedOutput(application.precondition:assertion.false)
    return a % b
