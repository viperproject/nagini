# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def signs() -> None:
    assert 7 // 2 == 3
    assert 7 % 2 == 1
    assert -7 // 2 == -4
    assert -7 % 2 == 1
    assert 7 // -2 == -4
    assert 7 % -2 == -1
    assert -7 // -2 == 3
    assert -7 % -2 == -1
    assert 6 // -2 == -3
    assert 6 % -2 == 0


def law(a: int, b: int) -> None:
    Requires(b != 0)
    assert a == b * (a // b) + a % b
    if b > 0:
        assert 0 <= a % b and a % b < b
    else:
        assert b < a % b and a % b <= 0


def euclidean_quotient() -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert 7 // -2 == -3


def euclidean_remainder() -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert 7 % -2 == 1
