# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Optional, Self


class A:
    def __init__(self) -> None:
        self.n = 0
        Ensures(Acc(self.n) and self.n == 0)

    def me(self) -> Self:
        Ensures(Result() is self)
        return self

    def first(self, o: Self) -> Self:
        Ensures(Result() is self)
        return self

    def second(self, o: Self) -> Self:
        Ensures(Result() is o)
        return o

    def same(self, o: Optional[Self]) -> bool:
        Ensures(Result() == (o is self))
        return o is self

    def second_wrong(self, o: Self) -> Self:
        #:: ExpectedOutput(postcondition.violated:assertion.false)||ExpectedOutput(postcondition.violated:assertion.false,L1)
        Ensures(Result() is self)
        return o


#:: Label(L1)
class B(A):
    def only_b(self) -> int:
        Ensures(Result() == 3)
        return 3


def client() -> None:
    b = B()
    y = b.me()
    assert y is b
    assert y.only_b() == 3
    assert isinstance(b.second(B()), B)
    assert b.same(y)
    assert not b.same(None)


def client_wrong() -> None:
    b = B()
    y = b.me()
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert not isinstance(y, B)
