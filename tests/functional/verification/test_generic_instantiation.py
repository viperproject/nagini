# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Generic, TypeVar
from nagini_contracts.contracts import *
from nagini_contracts.obligations import MustTerminate

T = TypeVar('T')


@Ghost
class GBox(Generic[T]):
    def __init__(self, v: T) -> None:
        Requires(MustTerminate(1))
        self.v = v
        Ensures(Acc(self.v) and self.v is v)


def regular() -> None:
    s = PSeq[int]()
    t: PSet[int] = PSet[int]()
    u = PSeq[int](1, 2)
    m = PMultiset[int](1, 1)
    Assert(len(u) == 2 and u[1] == 2)
    Assert(len(s) == 0)
    Assert(m.num(1) == 2)
    xs = list[int]()
    assert len(xs) == 0
    g = GBox[int](4)
    Assert(g.v == 4)
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(1 in t)


@Ghost
@Pure
def pure_seq() -> PSeq[int]:
    Ensures(len(Result()) == 1)
    return PSeq[int](3)
