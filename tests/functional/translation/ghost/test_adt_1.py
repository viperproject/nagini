# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.adt import ADT
from nagini_contracts.contracts import *
from typing import NamedTuple


@Ghost
class Shape(ADT):
    pass


@Ghost
class Circle(Shape, NamedTuple('Circle', [('radius', int)])):
    pass


def radius(c: Circle) -> int:
    #:: ExpectedOutput(invalid.program:invalid.ghost.return)
    return c.radius
