# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import Dict, List, Optional, Union


def literal() -> None:
    d = {'a': 1, 'b': 2}
    assert d.get('b', 0) == 2
    assert d.get('c', 7) == 7
    assert d.get('c', 7) + 1 == 8
    assert d.get('a') == 1
    assert d.get('c') is None
    assert d.get('c', None) is None
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert d.get('b', 0) == 0


def count(d: Dict[int, int], k: int) -> None:
    Requires(Acc(dict_pred(d)))
    Ensures(Acc(dict_pred(d)))
    Ensures(k in d and d[k] == Old(d.get(k, 0)) + 1)
    d[k] = d.get(k, 0) + 1


def lookup(d: Dict[str, int], k: str, default: int) -> int:
    Requires(Acc(dict_pred(d), 1/2))
    Ensures(Acc(dict_pred(d), 1/2))
    Ensures(Implies(k not in d, Result() == default))
    Ensures(Implies(k in d, Result() == d[k]))
    return d.get(k, default)


def next_default(calls: List[int]) -> int:
    Requires(Acc(list_pred(calls)))
    Ensures(Acc(list_pred(calls)) and len(calls) == Old(len(calls)) + 1)
    Ensures(Result() == 5)
    calls.append(5)
    return 5


def evaluated_once(d: Dict[int, int]) -> None:
    Requires(Acc(dict_pred(d)) and 1 in d)
    calls = []  # type: List[int]
    r = d.get(1, next_default(calls))
    assert r == d[1]
    assert len(calls) == 1


def other_type(d: Dict[str, int]) -> None:
    Requires(Acc(dict_pred(d)) and 'k' not in d and 'a' in d)
    r = d.get('k', 'none')
    assert isinstance(r, str)
    assert r == 'none'
    s = d.get('a', 'none')
    assert isinstance(s, int)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(r, int)


def list_default(d: Dict[int, List[int]]) -> None:
    Requires(Acc(dict_pred(d)) and 3 not in d)
    empty = []  # type: List[int]
    r = d.get(3, empty)
    assert r is empty and len(r) == 0


def no_permission(d: Dict[int, int]) -> int:
    #:: ExpectedOutput(application.precondition:insufficient.permission)
    return d.get(1, 0)
