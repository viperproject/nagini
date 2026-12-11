# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import NamedTuple, Union
from nagini_contracts.adt import ADT
from nagini_contracts.contracts import *


class Shape(ADT):
    pass


class Circle(Shape, NamedTuple('Circle', [('size', int)])):
    pass


class A:
    def __init__(self) -> None:
        self.size = 1


def size(u: Union[A, Circle]) -> int:
    #:: ExpectedOutput(invalid.program:invalid.acc)
    Requires(Acc(u.size))
    return u.size
