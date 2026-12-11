# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from resources.shadowing_import import exported
from typing import List


def pow(a: int, b: int) -> int:
    Ensures(Result() == a + b)
    return a + b


def len(xs: List[int]) -> str:
    Ensures(Result() == 'many')
    return 'many'


def cast(x: int) -> int:
    Ensures(Result() == x + 1)
    return x + 1


class id:
    def __init__(self, v: int) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v == v)


def client() -> None:
    assert pow(2, 3) == 5
    assert len([1]) == 'many'
    assert id(3).v == 3
    assert cast(3) == 4
    # exported's module imports an abs, which this one does not.
    assert exported() and abs(-3) == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert pow(2, 3) == 8
