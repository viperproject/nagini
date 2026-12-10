# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Generic, Optional, Self, TypeVar


T = TypeVar('T')
U = TypeVar('U')


class A:
    def __init__(self) -> None:
        self.n = 0
        Ensures(Acc(self.n) and self.n == 0)

    def me(self) -> Self:
        Ensures(Result() is self)
        return self

    def same_n(self, o: Self) -> bool:
        Requires(Acc(self.n) and Acc(o.n))
        Ensures(Acc(self.n) and Acc(o.n))
        Ensures(Result() == (o.n == self.n))
        return o.n == self.n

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


def read_through_me(a: A) -> int:
    Requires(Acc(a.n))
    Ensures(Acc(a.n) and Result() == a.n)
    return a.me().n


@Pure
def ident(o: U) -> U:
    return o


def subclass_through_me(b: B) -> None:
    assert b.me().only_b() == 3
    assert ident(b).me().only_b() == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert b.me().only_b() == 4


class G(Generic[T]):
    def __init__(self, v: T) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v is v)

    def me(self) -> Self:
        Ensures(Result() is self)
        return self

    @Pure
    def get(self) -> T:
        Requires(Acc(self.v))
        return self.v

    @Pure
    def __neg__(self) -> Self:
        return self

    @property
    def itself(self) -> Self:
        return self


def generic_self(g: G[int]) -> int:
    Requires(Acc(g.v) and g.v == 2)
    Ensures(Acc(g.v) and Result() == 6)
    assert g.me() is g
    return (-g).get() + g.itself.v + 2


class P:
    def __init__(self) -> None:
        self.n = 1
        Ensures(Acc(self.n) and self.n == 1)

    @property
    def itself(self) -> Self:
        return self


def property_self(p: P) -> int:
    Requires(Acc(p.n))
    Ensures(Acc(p.n) and Result() == p.n)
    return p.itself.n
