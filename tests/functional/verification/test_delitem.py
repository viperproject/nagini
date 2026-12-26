# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Generic, TypeVar

K = TypeVar('K')


class Counted(Generic[K]):
    def __init__(self) -> None:
        self.count = 0
        self.last = None  # type: object
        Ensures(Acc(self.count) and Acc(self.last) and self.count == 0)

    def __getitem__(self, key: K) -> int:
        return 0

    def __delitem__(self, key: K) -> None:
        Requires(Acc(self.count) and Acc(self.last))
        Ensures(Acc(self.count) and Acc(self.last))
        Ensures(self.count == Old(self.count) - 1 and self.last is key)
        Exsures(KeyError, Acc(self.count) and Acc(self.last) and self.count == Old(self.count))
        if self.count == 0:
            raise KeyError()
        self.count -= 1
        self.last = key


class Sub(Counted[int]):
    pass


def client(c: Counted[int], s: Sub) -> None:
    Requires(Acc(c.count) and Acc(c.last) and Acc(s.count) and Acc(s.last))
    Ensures(Acc(c.count) and Acc(c.last) and Acc(s.count) and Acc(s.last))
    Ensures(c.count == Old(c.count) - 1 and s.count == Old(s.count) - 1)
    Exsures(KeyError, True)
    del c[5], s[6]


def caught() -> None:
    c = Counted[int]()
    try:
        del c[1]
    except KeyError:
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert c.count == 1


def no_permission(c: Counted[int]) -> None:
    Exsures(KeyError, True)
    #:: ExpectedOutput(call.precondition:insufficient.permission)
    del c[5]
