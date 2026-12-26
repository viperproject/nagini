# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from nagini_contracts.obligations import MustTerminate
from enum import IntEnum
from typing import List, Union


class Color(IntEnum):
    RED = 0
    BLACK = 1

    @Pure
    def __str__(self) -> str:
        return "c"


class Shape(IntEnum):
    ROUND = 0

    def __str__(self) -> str:
        Ensures(Result() == "s")
        return "s"


class Count(int):
    @Pure
    def __str__(self) -> str:
        return "n"


class Node:
    def __init__(self, key: int) -> None:
        Ensures(Acc(self.key) and self.key == key)
        self.key: int = key

    @Pure
    def __str__(self) -> str:
        Requires(Acc(self.key))
        return "k" + str(self.key)


def digits() -> None:
    assert str(7) == "7"
    assert str(0) == "0"
    # Each step unfolds the definition of the digits once.
    assert str(1) == "1"
    assert str(12) == "12"
    assert str(-12) == "-12"
    assert str(120) == "120"
    assert (1, str(1207)) == (1, "1207")
    assert str(True) == "True"
    assert str(1 > 2) == "False"
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert str(12) == "21"


def counter() -> None:
    i = 6
    i += 1
    assert (i, str(i)) == (7, "7")


def parameter(i: int) -> None:
    assert str(i) == str(i)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(str(i)) == 1


def identity(i: int) -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert str(i) is str(i)


def bool_as_int(i: int) -> None:
    Requires(i == 1)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert str(i) == "1"


def terminates(xs: List[int]) -> str:
    Requires(Acc(list_pred(xs)))
    Requires(MustTerminate(5))
    return str(xs)


def changed() -> None:
    xs = [1]
    a = str(xs)
    xs.append(2)
    b = str(xs)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert a == b


def of_string(s: str) -> None:
    assert str(s) == s
    assert str("ab") == "ab"


def own_as_key(n: Node) -> None:
    Requires(Acc(n.key))
    d = {str(n): 3}
    assert d[str(n)] == 3


def own() -> None:
    n = Node(5)
    assert str(n) == str(n)
    assert str(Color.RED) == "c"
    s = str(Shape.ROUND)
    assert s == "s"


def own_int(c: Count, x: Union[int, str]) -> None:
    assert str(c) == "n"
    a = str(x)
    b = str(x)
    assert a == b
