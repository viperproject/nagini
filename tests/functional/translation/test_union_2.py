# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Union


class A:
    def __init__(self) -> None:
        self.x = 5


class B:
    pass


class K:
    def __init__(self, v: Union[A, B]) -> None:
        self.v = v


def narrowed_field(k: K) -> int:
    if isinstance(k.v, A):
        #:: ExpectedOutput(unsupported:'x' of a receiver that may be a B: B has no 'x' (isinstance narrows only the type of a local variable; assign the receiver to one))
        return k.v.x
    return 0
