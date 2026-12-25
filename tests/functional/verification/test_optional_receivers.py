# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Generic, List, Optional, Tuple, TypeVar
from nagini_contracts.contracts import *


class A:
    S = 1

    def __init__(self) -> None:
        self.x = 1
        Ensures(Acc(self.x) and self.x == 1)

    @Pure
    def f(self) -> int:
        return 2

    def m(self) -> int:
        Ensures(Result() == 3)
        return 3

    @Pure
    def __add__(self, other: int) -> int:
        return other + 1

    @Pure
    def __len__(self) -> int:
        return 5


def field(o: Optional[A]) -> int:
    Requires(Implies(o is not None, Acc(o.x)))
    #:: ExpectedOutput(expression.undefined:value.none)
    return o.x


def narrowed(o: Optional[A]) -> int:
    Requires(Implies(o is not None, Acc(o.x)))
    if o is not None:
        return o.x
    return 0


def known(o: Optional[A]) -> int:
    Requires(o is not None and Acc(o.x))
    Ensures(Acc(o.x) and Result() == o.x + o.f())
    return o.x + o.m() - 1


def write(o: Optional[A]) -> None:
    Requires(Implies(o is not None, Acc(o.x)))
    #:: ExpectedOutput(expression.undefined:value.none)
    o.x = 2


def call(o: Optional[A]) -> None:
    #:: ExpectedOutput(expression.undefined:value.none)
    o.m()


class E(Exception):
    pass


def raising() -> int:
    Exsures(E, True)
    raise E()


class B:
    def m(self, i: int) -> None:
        pass

    @staticmethod
    def s(i: int) -> int:
        Ensures(Result() == i)
        return i


def call_args_raise(o: Optional[B]) -> None:
    try:
        #:: ExpectedOutput(expression.undefined:value.none)
        o.m(raising())
    except E:
        pass


def static_call(o: Optional[B]) -> int:
    #:: ExpectedOutput(expression.undefined:value.none)
    return o.s(1)


def pure_call(o: Optional[A]) -> int:
    #:: ExpectedOutput(expression.undefined:value.none)
    return o.f()


def static_field(o: Optional[A]) -> int:
    #:: ExpectedOutput(expression.undefined:value.none)
    return o.S


def operators(o: Optional[A]) -> None:
    Requires(o is not None)
    assert o + 1 == 2
    assert len(o) == 5


def operator(o: Optional[A]) -> int:
    #:: ExpectedOutput(expression.undefined:value.none)
    return o + 1


def special_method(o: Optional[A]) -> int:
    #:: ExpectedOutput(expression.undefined:value.none)
    return len(o)


def none_cases(o: Optional[A]) -> None:
    Requires(o is None)
    assert not o == 5
    assert o != 5
    assert not o
    assert o == None


def conditional(o: Optional[A], a: A, c: bool) -> int:
    #:: ExpectedOutput(expression.undefined:value.none)
    return (o if c else a).f()


def trigger(xs: List[Optional[A]]) -> None:
    Requires(Acc(list_pred(xs)))
    Assert(Forall(int, lambda i: (Implies(0 <= i and i < len(xs) and xs[i] is not None,
                                          xs[i].f() == 2), [[xs[i].f()]])))


def to_seq(o: Optional[List[int]]) -> None:
    Requires(Implies(o is not None, Acc(list_pred(o))))
    #:: ExpectedOutput(expression.undefined:value.none)
    Assert(len(ToSeq(o)) >= 0)


def comprehension(o: Optional[List[int]]) -> None:
    Requires(Implies(o is not None, Acc(list_pred(o))))
    #:: ExpectedOutput(expression.undefined:value.none)
    r = [x for x in o]


def assigned(xs: List[int]) -> None:
    Requires(Acc(list_pred(xs)))
    r: Optional[List[int]] = [x for x in xs]
    assert r is not None and len(r) == len(xs)


class Node:
    def __init__(self) -> None:
        self.v = 0
        Fold(self.inv())
        Ensures(self.inv())

    @Predicate
    def inv(self) -> bool:
        return Acc(self.v)


def predicate(o: Optional[Node]) -> None:
    Requires(Implies(o is not None, Acc(o.inv(), 1/2)))
    Ensures(Implies(o is not None, Acc(o.inv(), 1/2)))


T = TypeVar('T')


class Tree(Generic[T]):
    def __init__(self, key: T) -> None:
        self.key = key
        self.left: Optional[Tree[T]] = None
        self.big = False
        Ensures(Acc(self.left) and Acc(self.big))

    @Predicate
    def tree(self) -> bool:
        return (Acc(self.left) and Acc(self.big) and
                Implies(self.left is not None, self.left.tree() and self.big))


def predicate_in_boolop(l: Tree[int]) -> Tree[int]:
    Requires(l.tree())
    Ensures(Result().tree())
    t = Tree(1)
    t.left = l
    t.big = True
    Fold(t.tree())
    return t


def predicate_in_boolop_false(l: Tree[int]) -> None:
    Requires(l.tree())
    t = Tree(1)
    t.left = l
    t.big = False
    #:: ExpectedOutput(fold.failed:assertion.false)
    Fold(t.tree())


def may_set(o: Optional[A]) -> None:
    Requires(Implies(o is not None, MaySet(o, 'x')))


def may_create(o: Optional[A]) -> None:
    Requires(Implies(o is not None, MayCreate(o, 'x')))


def contains(xs: Optional[List[int]], x: Optional[int]) -> bool:
    Requires(xs is not None and Acc(list_pred(xs)))
    return x in xs


def contains_none(xs: Optional[List[int]], x: int) -> bool:
    #:: ExpectedOutput(expression.undefined:value.none)
    return x in xs


class C:
    def __init__(self) -> None:
        pass

    @Pure
    def __add__(self, other: Optional['C']) -> int:
        return 1

    @Pure
    def __radd__(self, other: Optional['C']) -> int:
        return 2


def one_none(a: Optional[C], b: Optional[C]) -> int:
    Requires(a is not None or b is not None)
    Ensures(Implies(a is None, Result() == 2))
    return a + b


def two_nones(a: Optional[C], b: Optional[C]) -> int:
    #:: ExpectedOutput(expression.undefined:value.none)
    return a + b


def slice_known(xs: Optional[List[int]]) -> List[int]:
    Requires(xs is not None and Acc(list_pred(xs)))
    return xs[1:]


def slice_none(xs: Optional[List[int]]) -> List[int]:
    Requires(Implies(xs is not None, Acc(list_pred(xs))))
    #:: ExpectedOutput(expression.undefined:value.none)
    return xs[1:]


def tuple_slice(t: Optional[Tuple[int, int]]) -> None:
    #:: ExpectedOutput(expression.undefined:value.none)
    r: Tuple[int] = t[1:]


def to_ms(o: Optional[PSeq[int]]) -> None:
    #:: ExpectedOutput(expression.undefined:value.none)
    Assert(ToMS(o) == ToMS(o))


def list_of(t: Optional[Tuple[int, ...]]) -> List[int]:
    #:: ExpectedOutput(expression.undefined:value.none)
    return list(t)


def set_of(o: Optional[List[int]]) -> None:
    Requires(Implies(o is not None, Acc(list_pred(o))))
    #:: ExpectedOutput(expression.undefined:value.none)
    s = set(o)


def loop_known(o: Optional[List[int]]) -> None:
    Requires(o is not None and Acc(list_pred(o)))
    for x in o:
        pass


def loop_none(o: Optional[List[int]]) -> None:
    Requires(Implies(o is not None, Acc(list_pred(o))))
    #:: ExpectedOutput(expression.undefined:value.none)
    for x in o:
        pass


def forall_known(o: Optional[List[int]], i: int) -> None:
    Requires(o is not None and Acc(list_pred(o)))
    Requires(Forall(o, lambda x: x > 0))
    Requires(0 <= i and i < len(o))
    assert o[i] > 0


def forall_domain(o: Optional[List[int]]) -> None:
    Requires(Implies(o is not None, Acc(list_pred(o))))
    #:: ExpectedOutput(expression.undefined:value.none)
    Assert(Forall(o, lambda x: x == x))


def delete(o: Optional[A]) -> None:
    Requires(Implies(o is not None, Acc(o.x)))
    #:: ExpectedOutput(expression.undefined:value.none)
    del o.x


class CM:
    def __init__(self) -> None:
        pass

    def __enter__(self) -> int:
        return 1

    def __exit__(self, t: Optional[type], e: Optional[Exception], tb: Optional[object]) -> int:
        return 0


def with_known(cm: Optional[CM]) -> None:
    Requires(cm is not None)
    with cm as v:
        pass


def with_none(cm: Optional[CM]) -> None:
    #:: ExpectedOutput(expression.undefined:value.none)
    with cm as v:
        pass
