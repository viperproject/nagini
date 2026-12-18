# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Dict, List, Optional, Set, Tuple


def of_list(xs: List[int]) -> Tuple[int, ...]:
    Requires(Acc(list_pred(xs)))
    Ensures(Acc(list_pred(xs)))
    Ensures(len(Result()) == len(xs))
    Ensures(Forall(int, lambda i: Implies(0 <= i and i < len(xs), Result()[i] == xs[i])))
    return tuple(xs)


def client() -> None:
    t = tuple([1, 2])
    assert len(t) == 2
    assert t[0] == 1 and t[1] == 2
    assert t == (1, 2)
    e: Tuple[int, ...] = tuple()
    assert len(e) == 0
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert t[1] == 1


def of_others(s: str, d: Dict[str, int], u: Tuple[int, str]) -> None:
    Requires(Acc(dict_pred(d)))
    assert len(tuple(s)) == len(s)
    assert len(tuple(d)) == len(d)
    r = tuple(range(3))
    assert len(r) == 3 and r[2] == 2
    v = tuple(u)
    assert v[0] == u[0]


def of_set(s: Set[int]) -> Tuple[int, ...]:
    Requires(Acc(set_pred(s)))
    Ensures(Acc(set_pred(s)) and len(Result()) == len(s))
    return tuple(s)


@Pure
def pure_len(xs: List[int]) -> int:
    Requires(Acc(list_pred(xs)))
    Ensures(Result() == len(xs))
    return len(tuple(xs))


def fresh(xs: List[int]) -> None:
    Requires(Acc(list_pred(xs)))
    a = tuple(xs)
    b = tuple(xs)
    assert a == b
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert a is b


#:: ExpectedOutput(postcondition.violated:assertion.false)
def of_optionals(xs: List[Optional[int]]) -> Tuple[int, ...]:
    Requires(Acc(list_pred(xs)))
    return tuple(xs)


def item_types(xs: List[bool]) -> None:
    Requires(Acc(list_pred(xs)) and len(xs) > 0)
    assert isinstance(tuple(xs)[0], bool)
