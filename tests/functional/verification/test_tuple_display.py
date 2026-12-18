# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class C:
    def __init__(self, v: int) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v == v)


def unpack_constructors() -> None:
    a, b = C(1), C(2)
    assert a.v + b.v == 3


def tuple_of_constructors() -> None:
    t = C(1), C(2)
    assert t[0].v == 1 and t[1].v == 2


def unpack_list_and_str() -> None:
    a, b = [1], "xy"
    assert a[0] == 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert a[0] == 2
