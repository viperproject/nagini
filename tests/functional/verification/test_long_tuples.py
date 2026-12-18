# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Optional, Tuple

SBOX = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
RCON = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)


def tables() -> None:
    assert SBOX[0] == 1 and RCON[10] == 11
    assert len(SBOX) == 10 and len(RCON) == 11
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert SBOX[0] == 5


def two_lengths(n: int) -> None:
    a = (n, 2, 3, 4, 5, 6, 7, 8, 9, 10)
    b = (n, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)
    assert len(a) == 10 and len(b) == 11 and a[0] == b[0]
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def unpack() -> int:
    Ensures(Result() == 11)
    a, b, c, d, e, f, g, h, i, j = SBOX
    return a + j


def ten(n: int) -> Tuple[int, int, int, int, int, int, int, int, int, int]:
    Ensures(len(Result()) == 10 and Result()[0] == n and Result()[9] == n)
    return (n, n, n, n, n, n, n, n, n, n)


def client() -> int:
    Ensures(Result() == 6)
    a, b, c, d, e, f, g, h, i, j = ten(3)
    return a + j


def optional_items(a: Optional[int], b: Optional[int]) -> None:
    Requires(a is None and b is not None)
    t = (a, b, b, b, b, b, b, b, b, b)
    assert t[0] is None and t[9] == b
