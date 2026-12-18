# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List


def m() -> None:
    a = [1,2,3,4,5]
    assert a[-2] == 4
    b = a[:]
    assert b[0] == 1
    assert len(b) == 5
    assert b[3] == 4
    Assert(ToSeq(a) == ToSeq(b))
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def m2() -> None:
    a = [1,2,3,4,5]
    assert a[-2] == 4
    b = a[2:]
    assert b[0] == 3
    assert len(b) == 3
    assert b[2] == 5
    #:: ExpectedOutput(application.precondition:assertion.false)
    c = b[3]


def m3() -> None:
    a = [1,2,3,4,5]
    assert a[-2] == 4
    b = a[:3]
    assert b[0] == 1
    assert len(b) == 3
    assert b[2] == 3
    assert b[-3] == 1
    #:: ExpectedOutput(application.precondition:assertion.false)
    c = b[-4]


def m_tuple() -> None:
    a = (1,2,3,4,5)
    assert a[-2] == 4
    b = a[:]
    assert b[0] == 1
    assert len(b) == 5
    assert b[3] == 4
    Assert(ToSeq(a) == ToSeq(b))
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def m2_tuple() -> None:
    a = (1, 2, 3, 4, 5)
    assert a[-2] == 4
    b = a[2:]
    assert b[0] == 3
    assert len(b) == 3
    assert b[2] == 5
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def m3_tuple() -> None:
    a = (1, 2, 3, 4, 5)
    assert a[-2] == 4
    b = a[:3]
    assert b[0] == 1
    assert len(b) == 3
    assert b[2] == 3
    assert b[-3] == 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def m_bytes() -> None:
    a = b'12345'
    assert a[-2] == 4 + 48
    b = a[:]
    assert b[0] == 1 + 48
    assert len(b) == 5
    assert b[3] == 4 + 48
    assert a == b
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def m2_bytes() -> None:
    a = b'12345'
    assert a[-2] == 4 + 48
    b = a[2:]
    assert b[0] == 3 + 48
    assert len(b) == 3
    assert b[2] == 5 + 48
    assert b == b'345'
    #:: ExpectedOutput(application.precondition:assertion.false)
    c = b[3]


def m3_bytes() -> None:
    a = b'12345'
    assert a[-2] == 4 + 48
    b = a[:3]
    assert b[0] == 1 + 48
    assert len(b) == 3
    assert b[2] == 3 + 48
    assert b[-3] == 1 + 48
    assert b == b'123'
    #:: ExpectedOutput(application.precondition:assertion.false)
    c = b[-4]


def m4_bytes(a: bytes) -> None:
    Requires(len(a) == 5)
    b = a[2:100]
    c = a[2:]
    assert b == c
    d = a[-100:]
    assert d == a
    e = a[1:-1]
    f = a[1:4]
    assert e == f
    g = a[3:1]
    assert len(g) == 0
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def m_inline(xs: List[int], b: bytes, t: str) -> None:
    Requires(Acc(list_pred(xs)) and len(xs) == 5)
    Requires(len(b) == 5 and len(t) == 5)
    assert len(xs[1:3]) == 2
    assert xs[1:3][0] == xs[1]
    s = 0
    for x in xs[1:3]:
        s += x
    assert len(b[1:3]) == 2
    assert b[2:100] == b[2:]
    assert b[1:3][0] == b[1]
    assert len(t[1:3]) == 2
    assert len(range(10)[2:5]) == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(b[1:3]) == 3


def m_range() -> None:
    a = range(1,6)
    assert a[-2] == 4
    b = a[:]
    assert b[0] == 1
    assert len(b) == 5
    assert b[3] == 4
    Assert(ToSeq(a) == ToSeq(b))
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False


def m2_range() -> None:
    a = range(1,6)
    assert a[-2] == 4
    b = a[2:]
    assert b[0] == 3
    assert len(b) == 3
    assert b[2] == 5
    assert b == range(3,6)
    #:: ExpectedOutput(application.precondition:assertion.false)
    c = b[3]


def m3_range() -> None:
    a = range(1,6)
    assert a[-2] == 4
    b = a[:3]
    assert b[0] == 1
    assert len(b) == 3
    assert b[2] == 3
    assert b[-3] == 1
    assert b == range(1,4)
    #:: ExpectedOutput(application.precondition:assertion.false)
    c = b[-4]