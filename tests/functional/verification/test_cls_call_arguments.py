# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class A:
    def __init__(self, k: int, values: int = 7, *rest: int) -> None:
        Ensures(Acc(self.k) and self.k == k)
        Ensures(Acc(self.v) and self.v == values)
        Ensures(Acc(self.r) and self.r == len(rest))
        self.k: int = k
        self.v: int = values
        self.r: int = len(rest)

    @classmethod
    def keyword(cls, n: int) -> 'A':
        Ensures(Acc(Result().k) and Result().k == 1)
        Ensures(Acc(Result().v) and Result().v == n)
        return cls(1, values=n)

    @classmethod
    def reordered(cls, n: int) -> 'A':
        Ensures(Acc(Result().k) and Result().k == n)
        Ensures(Acc(Result().v) and Result().v == 2)
        return cls(values=2, k=n)

    @classmethod
    def default(cls) -> 'A':
        Ensures(Acc(Result().v) and Result().v == 7)
        return cls(1)

    @classmethod
    def rest(cls) -> 'A':
        Ensures(Acc(Result().r) and Result().r == 2)
        return cls(1, 2, 3, 4)

    @classmethod
    def wrong(cls, n: int) -> 'A':
        Ensures(Acc(Result().v))
        #:: ExpectedOutput(postcondition.violated:assertion.false)
        Ensures(Result().v == 7)
        return cls(1, values=n)


class NoInit:
    @classmethod
    def make(cls) -> 'NoInit':
        return cls()
