# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Generic, Optional, TypeVar
from nagini_contracts.contracts import *


class A:
    def __init__(self, x: int) -> None:
        self.x = x
        Ensures(Acc(self.x) and self.x == x)

    @Pure
    def f(self) -> int:
        return 1

    @Pure
    def __neg__(self) -> int:
        return -1


class B(A):
    @Pure
    def only_b(self) -> int:
        return 3


T = TypeVar('T', bound=A)
U = TypeVar('U')


def field(o: T) -> int:
    Requires(Acc(o.x))
    Ensures(Acc(o.x) and Result() == o.x)
    return o.x


def method(o: T) -> int:
    Ensures(Result() == 1)
    return o.f()


def unary(o: T) -> int:
    Ensures(Result() == -1)
    return -o


@Pure
def ident(o: T) -> T:
    return o


def field_of_result(a: A) -> int:
    Requires(Acc(a.x))
    Ensures(Acc(a.x) and Result() == a.x)
    return ident(a).x


def subclass_result(b: B) -> None:
    assert ident(b).only_b() == 3
    assert isinstance(ident(b), B)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert ident(b).only_b() == 4


def conditional(o: Optional[T], x: T) -> T:
    Ensures(Result() is (x if o is None else o))
    return x if o is None else o


def outer(y: T, z: T) -> T:
    Ensures(Result() is y)
    return ident(y)


def outer_wrong(y: T, z: T) -> T:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() is y)
    return ident(z)


class Box(Generic[U]):
    def __init__(self, v: U) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v is v)

    @Pure
    def __neg__(self) -> U:
        Requires(Acc(self.v))
        return self.v

    @Pure
    def get(self) -> U:
        Requires(Acc(self.v))
        return self.v

    def pick(self, t: T) -> T:
        Ensures(Result() is t)
        return t


class IntBox(Box[int]):
    pass


BB = TypeVar('BB', bound='Box[int]')


def generic_bound(b: BB) -> int:
    Requires(Acc(b.v) and b.v == 2)
    Ensures(Result() == 3)
    return b.v + 1


def unary_result(b: Box[int]) -> int:
    Requires(Acc(b.v) and b.v == 2)
    Ensures(Result() == 3)
    return -b + 1


def subclass_of_generic(b: IntBox) -> int:
    Requires(Acc(b.v) and b.v == 2)
    Ensures(Result() == 3)
    return b.get() + 1


def own_and_class_type_vars(b: Box[int], c: B) -> None:
    assert b.pick(c).only_b() == 3


class C(A):
    @Pure
    def __add__(self, o: T) -> T:
        return o

    @Pure
    def __pos__(self: T) -> T:
        return self

    @property
    def same(self: T) -> T:
        return self


class D(C):
    @Pure
    def only_d(self) -> int:
        return 5


def own_type_var_operators(d: D, e: D) -> None:
    assert (d + e).only_d() == 5
    assert (+d).only_d() == 5
    assert d.same.only_d() == 5
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert (+d).only_d() == 4
