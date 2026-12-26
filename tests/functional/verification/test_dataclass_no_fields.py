# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from dataclasses import dataclass
from typing import Generic, TypeVar
from nagini_contracts.contracts import *

T = TypeVar('T')


@dataclass(frozen=True)
class Term:
    @Pure
    def size(self) -> int:
        return 1


@dataclass(frozen=True)
class Var(Term):
    name: str


@dataclass(frozen=True)
class Hole(Term):
    pass


def terms() -> None:
    t = Term()
    assert isinstance(t, Term)
    v = Var("a")
    assert v.name == "a"
    h = Hole()
    assert isinstance(h, Hole) and isinstance(h, Term)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(t, Var)


class Base:
    def __init__(self) -> None:
        self.x = 1
        Ensures(Acc(self.x) and self.x == 1)


@dataclass
class WithoutSuper(Base):
    pass


def init_of_superclass_not_called() -> None:
    a = WithoutSuper()
    #:: ExpectedOutput(assert.failed:insufficient.permission)
    assert a.x == 1


@dataclass
class PostInit:
    def __post_init__(self) -> None:
        Requires(False)


def post_init_called() -> None:
    #:: ExpectedOutput(call.precondition:assertion.false)
    PostInit()


@dataclass
class Empty(Generic[T]):
    @Pure
    def is_empty(self) -> bool:
        return True


def generic() -> None:
    e: Empty[int] = Empty()
    assert e.is_empty()
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert not e.is_empty()
