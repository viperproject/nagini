# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.adt import ADT
from nagini_contracts.contracts import *
from typing import NamedTuple


class Cell:
    def __init__(self) -> None:
        self.v = 0


@Ghost
class Shape(ADT):
    pass


@Ghost
class Circle(Shape, NamedTuple('Circle', [('radius', int)])):
    pass


def increment(c: Cell) -> int:
    Requires(Acc(c.v))
    Ensures(Acc(c.v))
    c.v += 1
    return c.v


def impure_argument(c: Cell) -> None:
    Requires(Acc(c.v))
    #:: ExpectedOutput(invalid.program:invalid.ghost.call)
    s = Circle(increment(c))
