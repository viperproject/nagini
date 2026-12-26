# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass, field
from typing import ClassVar, List
from nagini_contracts.contracts import *


@dataclass
class WithProperty:
    @property
    def double(self) -> int:
        Requires(Acc(self.x))
        return self.x * 2

    x: int
    y: int = 3

    @property
    def total(self) -> int:
        Requires(Acc(self.x) and Acc(self.y))
        return self.x + self.y


def with_property() -> None:
    a = WithProperty(5)
    assert a.x == 5 and a.y == 3
    assert a.total == 8
    b = WithProperty(5, 6)
    assert b.double == 10 and b.y == 6


@dataclass
class ReadFirst:
    def swapped(self) -> int:
        Requires(Acc(self.b) and Acc(self.a))
        Ensures(Acc(self.b) and Acc(self.a))
        return self.b - self.a

    a: int
    b: int


def read_first() -> None:
    r = ReadFirst(1, 2)
    assert r.a == 1
    assert r.b == 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert r.a == 2


@dataclass
class WithClassVar:
    LIMIT: ClassVar[int] = 7
    x: int


def with_class_var() -> None:
    c = WithClassVar(5)
    assert c.x == 5
    assert WithClassVar.LIMIT == 7


@dataclass
class WithUnannotated:
    limit = 7
    x: int


def with_unannotated() -> None:
    u = WithUnannotated(5)
    assert u.x == 5
    assert WithUnannotated.limit == 7


@dataclass
class Base:
    x: int
    name: str


@dataclass
class Derived(Base):
    z: int
    items: List[int] = field(default_factory=list)


@dataclass
class Last(Derived):
    pass


def inherited() -> None:
    d = Derived(1, 'n', 2)
    assert d.x == 1 and d.name == 'n' and d.z == 2
    assert len(d.items) == 0
    e = Last(1, 'n', 3, [4])
    assert e.z == 3
    assert e.items[0] == 4
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert e.x == 3


class Kind:
    A = 1
    B = 2


@dataclass
class Redeclared(Derived):
    x: int = 8
    name: str = 'm'
    z: int = 9


def redeclared() -> None:
    r = Redeclared(5)
    assert r.x == 5 and r.name == 'm' and r.z == 9


@dataclass
class Forward:
    later: 'Later'


class Later:
    pass


def forward() -> None:
    l = Later()
    assert Forward(l).later is l


@dataclass
class Defaulted:
    x: int = Kind.B


@dataclass
class DefaultedToo(Defaulted):
    y: int = 2


def defaults() -> None:
    assert Defaulted().x == 2
    d = DefaultedToo()
    assert d.x == 2 and d.y == 2
    e = DefaultedToo(5)
    assert e.x == 5 and e.y == 2


@dataclass(frozen=True)
class FrozenBase:
    x: int

    @property
    def next(self) -> int:
        return self.x + 1


@dataclass(frozen=True)
class Frozen(FrozenBase):
    y: int


def frozen() -> None:
    f = Frozen(1, 2)
    assert f.x == 1 and f.y == 2
    assert f.next == 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert f.y == 1
