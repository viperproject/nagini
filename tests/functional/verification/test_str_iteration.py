# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List


def has_a(s: str) -> bool:
    Ensures(Result() == ('a' in s))
    for c in s:
        Invariant(Forall(Previous(c), lambda d: d != 'a'))
        if c == 'a':
            return True
    return False


def count(s: str, x: str) -> int:
    Requires(len(x) == 1)
    Ensures(Result() >= 0 and Result() <= len(s))
    Ensures(Implies(Result() > 0, x in s))
    n = 0
    for c in s:
        Invariant(n >= 0 and n <= len(Previous(c)))
        Invariant(Implies(n > 0, x in s))
        if c == x:
            n += 1
    return n


def chars(s: str) -> List[str]:
    Ensures(Acc(list_pred(Result())) and len(Result()) == len(s))
    res = []  # type: List[str]
    for c in s:
        Invariant(Acc(list_pred(res)) and len(res) == len(Previous(c)))
        assert c in s and len(c) == 1
        res.append(c)
    return res


def positions(s: str) -> int:
    Ensures(Result() >= 0)
    n = 0
    for i, c in enumerate(s):
        Invariant(n >= 0)
        n += i
    return n


def common(s: str, t: str) -> bool:
    Ensures(Implies(Result(), Exists(s, lambda c: c in t)))
    for c in s:
        for d in t:
            if c == d:
                return True
    return False


def first_digit(s: str) -> int:
    Ensures(Result() >= -1 and Result() < len(s))
    i = 0
    for c in s:
        Invariant(i == len(Previous(c)))
        if c in "0123456789":
            break
        i += 1
    if i == len(s):
        return -1
    return i


def no_a(s: str) -> None:
    Requires(Forall(s, lambda c: c != 'a'))
    assert 'a' not in s
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert 'b' not in s


def witness(s: str) -> None:
    Requires('a' in s)
    Assert(Exists(s, lambda c: c == 'a'))
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(Exists(s, lambda c: c == 'b'))


def as_seq(s: str) -> None:
    Requires(len(s) == 2)
    Assert(len(ToSeq(s)) == 2)
    Assert(ToSeq(s)[0] == s[0])


def chained(s: str, t: str, u: str) -> None:
    Requires(Forall(s, lambda c: c in t))
    Requires(Forall(t, lambda c: c in u))
    Requires(Forall(u, lambda c: c in s))
    Requires('q' in s and 'r' in t)
    assert 'q' in u
    assert 'r' in s
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert 'z' in s


def indexed(s: str) -> None:
    Requires(len(s) > 1 and Forall(s, lambda c: c != 'a'))
    assert s[0] != 'a' and s[-1] != 'a'
    Assert(Forall(int, lambda i: Implies(0 <= i and i < len(s), s[i] != 'a')))
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert s[1] != 'b'


def all_digits(s: str) -> None:
    Requires(Forall(s, lambda c: c in "0123456789"))
    i = 0
    while i < len(s):
        Invariant(0 <= i and i <= len(s))
        assert s[i] in "0123456789"
        i += 1


def client() -> None:
    assert has_a("xay")
    assert not has_a("xyz")
    assert len(chars("ab")) == 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert has_a("xyz")


def wrong_char(s: str) -> None:
    for c in s:
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert c == 'a'
