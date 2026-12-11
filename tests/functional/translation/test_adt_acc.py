# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import NamedTuple
from nagini_contracts.adt import ADT
from nagini_contracts.contracts import *


class Shape(ADT):
    pass


class Circle(Shape, NamedTuple('Circle', [('size', int)])):
    pass


def size(s: Circle) -> int:
    #:: ExpectedOutput(invalid.program:invalid.acc)
    Requires(Acc(s.size))
    return s.size
