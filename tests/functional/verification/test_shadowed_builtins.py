# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from resources.shadowing_import import exported
from typing import List, TypeVar

Ids = List[int]
T = TypeVar('T')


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


def local_shadows_class() -> int:
    Ensures(Result() == 4)
    id = 3
    id = id + 1
    return id


def comprehension_shadows_class() -> None:
    xs = [2]
    ys = [id for id in xs]
    assert ys[0] == 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert ys[0] == 3


def local_shadows_class_annotated() -> None:
    id: int = 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert id != 3


def local_shadows_builtin() -> None:
    list = [4, 6]
    assert list[0] == 4
    str = 'x'
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert str != 'x'


def local_shadows_alias_and_type_var() -> None:
    Ids = 3
    T = Ids + 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert T != 4


class Holder:
    id = 3
    Ids = 4


def class_attribute_shadows_class_and_alias() -> None:
    assert Holder.id + Holder.Ids == 7
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert Holder.id == 4


LIMIT = 5


class Limits:
    BELOW = LIMIT + 1
    LIMIT = 10
    ABOVE = LIMIT + 1

    def limit(self, n: int = LIMIT) -> int:
        Ensures(Result() == n)
        return n


def class_body_reads_global_then_member() -> None:
    assert Limits.BELOW == 6 and Limits.ABOVE == 11
    assert Limits().limit() == 10
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert Limits.BELOW == 11


def parameter_shadows_ellipsis(Ellipsis: int) -> None:
    Requires(Ellipsis == 5)
    assert Ellipsis + 1 == 6
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert Ellipsis == 6
