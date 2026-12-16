# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

# The result of a built-in operator or method on a generic container has the
# type arguments its declaration gives it, e.g. the receiver's.

from typing import Dict, List, Tuple, TypeVar, Union

from nagini_contracts.contracts import *

T = TypeVar('T')
L = TypeVar('L', bound=List[int])
S = TypeVar('S', bound=PSeq[int])


def binop_index() -> None:
    Assert((PSeq(1) + PSeq(2))[0] == 1)


def binop_toms() -> None:
    s = PSeq(1, 2, 2)  # type: PSeq[int]
    Assert(len(ToMS(s + s)) >= 0)


def binop_toseq() -> None:
    Assert(ToSeq(PSeq(1) + PSeq(2))[0] == 1)


def update_result() -> None:
    s = PSeq(1, 2)  # type: PSeq[int]
    Assert(s.update(0, 5)[0] == 5)


def pset_binop() -> None:
    a = PSet(1, 2)  # type: PSet[int]
    b = PSet(2, 3)  # type: PSet[int]
    Assert(len(ToSeq(a + b)) >= 0)


def pmultiset_binop() -> None:
    m = PMultiset(1, 2)  # type: PMultiset[int]
    Assert((m + m).num(1) == 2)


def list_mul_unpack(n: int) -> int:
    Requires(n >= 0)
    Ensures(Result() == n)
    a, b = 0, [0] * n
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(b) == n + 1
    return a + len(b)


def list_add_tuple(xs: List[int]) -> Tuple[int, List[int]]:
    Requires(Acc(list_pred(xs)))
    Ensures(Acc(list_pred(xs)) and Acc(list_pred(Result()[1])))
    Ensures(len(Result()[1]) == len(xs) + 1)
    return (0, xs + [1])


def list_copy_sorted(xs: List[int]) -> int:
    Requires(Acc(list_pred(xs)) and len(xs) > 0)
    t = (sorted(xs), xs.copy(), xs * 2)
    return t[0][0] + t[1][0] + t[2][0]


def list_add_generic(xs: List[T]) -> List[T]:
    Requires(Acc(list_pred(xs)))
    Ensures(Acc(list_pred(xs)) and Acc(list_pred(Result())))
    Ensures(len(Result()) == 2 * len(xs))
    t = (xs + xs, 0)
    return t[0]


def list_bound(x: L) -> None:
    Requires(Acc(list_pred(x)) and len(x) > 0)
    t = (x + [1], x.copy(), x * 2, 0)
    assert len(t[0]) == len(x) + 1
    assert isinstance(t[0][0], int)


def list_bound_copy(x: L) -> None:
    Requires(Acc(list_pred(x)) and len(x) > 0)
    t = (x.copy(), 0)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(t[0]) == 0


def pseq_bound(x: S) -> None:
    Requires(len(x) > 1)
    t = (x.take(1), x.drop(1), x + x, 0)
    Assert(len(t[0]) == 1)
    Assert(len(t[2]) == 2 * len(x))
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(len(t[1]) == len(x))


def list_union(x: Union[List[int], List[str]]) -> None:
    Requires(Acc(list_pred(x)) and len(x) > 0)
    t = (x.copy(), x + x)
    assert len(t[0]) == len(x)
    o = t[0][0]  # type: object
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(o, int)


def list_copy_through_class(xs: List[int]) -> int:
    Requires(Acc(list_pred(xs)))
    t = (list.copy(xs), 0)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(t[0]) == len(xs) + 1
    return t[1]


def list_pop(xs: List[int]) -> int:
    Requires(Acc(list_pred(xs)) and len(xs) > 0)
    x = xs.pop()
    o1 = x  # type: object
    assert isinstance(o1, int)
    o2 = x  # type: object
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(o2, str)
    return x


def str_split(s: str) -> int:
    n = 0
    for w in s.split(","):
        o = w  # type: object
        assert isinstance(o, str)
        n = n + 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    a, b = s.split(",")
    return n


def dict_keys_values(d: Dict[str, int]) -> None:
    Requires(Acc(dict_pred(d)))
    for v in d.values():
        assert isinstance(v, int)
    t = (d.keys(), 0)
    o1 = t[0]  # type: object
    assert isinstance(o1, set)
    o2 = t[0]  # type: object
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(o2, list)
