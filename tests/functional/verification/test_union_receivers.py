# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Generic, List, NamedTuple, Optional, Tuple, TypeVar, Union
from nagini_contracts.adt import ADT
from nagini_contracts.contracts import *


class A:
    def __init__(self) -> None:
        self.x = 1
        Ensures(Acc(self.x) and self.x == 1)

    def call_result(self, u: Union['A', 'C'], a: 'A') -> None:
        # h is defined below
        u.h().u = a
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert False

    def m(self, k: int = 0) -> int:
        Ensures(Result() == k)
        return k

    @Pure
    def f(self, k: int) -> int:
        return k

    def v(self) -> int:
        Ensures(Result() == 1)
        return 1

    def h(self) -> 'H':
        Ensures(Acc(Result().u))
        return H(self)

    @Pure
    def P(self) -> int:
        return 1

    @property
    def p(self) -> int:
        Ensures(Result() == 1)
        return 1

    @Pure
    def __neg__(self) -> int:
        return -1

    def __invert__(self) -> int:
        Ensures(Result() == 7)
        return 7

    def later(self, u: Union['A', 'C']) -> int:
        Requires(Acc(u.x))
        Ensures(Acc(u.x) and Result() == u.x)
        return u.x


class B:
    pass


class C:
    def __init__(self) -> None:
        self.x = 2
        Ensures(Acc(self.x) and self.x == 2)

    def m(self, k: int = 0) -> int:
        Ensures(Result() == k + 1)
        return k + 1

    @Pure
    def f(self, k: int) -> int:
        return k + 1

    def v(self) -> None:
        pass

    def h(self) -> 'H':
        Ensures(Acc(Result().u))
        return H(self)

    @Pure
    def P(self) -> int:
        return 2

    @property
    def p(self) -> int:
        Ensures(Result() == 2)
        return 2

    @Pure
    def __neg__(self) -> int:
        return -2

    def __invert__(self) -> int:
        Ensures(Result() == 8)
        return 8

    @Pure
    def __bool__(self) -> bool:
        return False


class H:
    def __init__(self, u: Union[A, C]) -> None:
        self.u = u
        Ensures(Acc(self.u) and self.u is u)


def narrowed(u: Union[A, B]) -> int:
    Requires(Acc(u.x) if isinstance(u, A) else True)
    Ensures(Acc(u.x) if isinstance(u, A) else True)
    Ensures(Result() == (u.x if isinstance(u, A) else 0))
    if isinstance(u, A):
        return u.x
    return 0


def narrowed_to_union(u: Union[A, B, C]) -> None:
    Requires(Acc(u.x) if not isinstance(u, B) else True)
    if not isinstance(u, B):
        u.x = 3
        assert u.x == 3
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert isinstance(u, A)


def field_receiver(h: H) -> None:
    Requires(Acc(h.u) and Acc(h.u.x))
    Ensures(Acc(h.u) and Acc(h.u.x) and h.u.x == 3)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(h.u.x == 4)
    h.u.x = 3


def call_arguments(h: H) -> None:
    Requires(Acc(h.u))
    r = h.u.m(k=5)
    assert r == (5 if isinstance(h.u, A) else 6)
    assert h.u.m() <= 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert r == 5


def pure_call(h: H) -> int:
    Requires(Acc(h.u))
    Ensures(Acc(h.u) and Result() == h.u.f(1))
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 1)
    return h.u.f(1)


def property_(u: Union[A, C]) -> None:
    assert u.p == (1 if isinstance(u, A) else 2)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert u.p == 1


def operators(u: Union[A, C]) -> int:
    Requires(-u < 0)
    Ensures(Result() == (-1 if isinstance(u, A) else -2))
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == -1)
    assert ~u == (7 if isinstance(u, A) else 8)
    return -u


def popped(us: List[Union[A, C]]) -> None:
    Requires(list_pred(us) and len(us) == 2)
    r = us.pop().m(1)
    assert len(us) == 1
    assert r == 1 or r == 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(us) == 0


def replace(h: H, a: A) -> int:
    Requires(Acc(h.u))
    Ensures(Acc(h.u) and h.u is a and Result() == 0)
    h.u = a
    return 0


def receiver_before_arguments(h: H, a: A) -> None:
    Requires(Acc(h.u) and isinstance(h.u, C))
    r = h.u.m(replace(h, a))
    assert r == 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert r == 0


def optional_write(u: Optional[Union[A, C]]) -> None:
    Requires(Acc(u.x) if u is not None else True)
    #:: ExpectedOutput(expression.undefined:value.none)
    u.x = 3


def optional_call(u: Optional[Union[A, C]]) -> None:
    #:: ExpectedOutput(expression.undefined:value.none)
    u.m()


def truth(u: Union[A, C]) -> None:
    if u:
        assert isinstance(u, A)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(u, A)


def optional_truth(u: Optional[Union[A, C]], c: Optional[C]) -> None:
    if u:
        assert isinstance(u, A)
    assert not c
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert u


def void_case(u: Union[A, C]) -> Optional[int]:
    Ensures(Result() is None if isinstance(u, C) else Result() is not None and Result() == 1)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() is None)
    return u.v()


def named_like_a_class(u: Union[A, C]) -> int:
    Ensures(Result() == (1 if isinstance(u, A) else 2))
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 1)
    return u.P()


T = TypeVar('T')


class Box(Generic[T]):
    def __init__(self, v: T) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v is v)


class Maybe(Generic[T]):
    def __init__(self, v: Optional[T]) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v is v)

    def empty(self) -> bool:
        Requires(Acc(self.v))
        Ensures(Acc(self.v) and Implies(self.v is None, Result()))
        #:: ExpectedOutput(postcondition.violated:assertion.false)
        Ensures(Result())
        return not self.v


def generic(u: Union[Box[int], Box[str]]) -> object:
    Requires(Acc(u.v))
    Ensures(Acc(u.v) and Result() is u.v)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() is None)
    return u.v


class N:
    def __init__(self, nxt: Optional[Union[A, C]]) -> None:
        self.nxt = nxt
        Ensures(Acc(self.nxt) and self.nxt is nxt)


class M:
    def __init__(self, nxt: Optional[Union[A, C]]) -> None:
        self.nxt = nxt
        Ensures(Acc(self.nxt) and self.nxt is nxt)


def nested(u: Union[N, M]) -> int:
    Requires(Acc(u.nxt) and u.nxt is not None and Acc(u.nxt.x))
    Ensures(Acc(u.nxt) and u.nxt is not None and Acc(u.nxt.x) and Result() == u.nxt.x)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 1)
    return u.nxt.x


class P:
    def __init__(self) -> None:
        self.f = 1
        Fold(self.inv())
        Ensures(self.inv())

    @Predicate
    def inv(self) -> bool:
        return Acc(self.f) and self.f == 1


class Q:
    def __init__(self) -> None:
        self.f = 2
        Fold(self.inv())
        Ensures(self.inv())

    @Predicate
    def inv(self) -> bool:
        return Acc(self.f) and self.f == 2


def predicates(u: Union[P, Q]) -> int:
    Requires(u.inv())
    Ensures(u.inv() and Result() == Unfolding(u.inv(), u.f))
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 1)
    Unfold(u.inv())
    r = u.f
    Fold(u.inv())
    return r


@Inline
def refold(u: Union[P, Q]) -> None:
    Unfold(u.inv())
    Fold(u.inv())


def inlined(u: Union[P, Q]) -> None:
    Requires(u.inv())
    Ensures(u.inv())
    refold(u)


def predicate_permission(u: Union[P, Q]) -> None:
    Requires(Acc(u.inv(), 1/2))
    Ensures(Acc(u.inv(), 1/2))
    #:: ExpectedOutput(postcondition.violated:insufficient.permission)
    Ensures(u.inv())


class Shape(ADT):
    pass


class Circle(Shape, NamedTuple('Circle', [('size', int)])):
    pass


class Square(Shape, NamedTuple('Square', [('size', int)])):
    pass


def adt(s: Union[Circle, Square]) -> int:
    Ensures(Result() == s.size)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 3)
    return s.size


class K:
    @Pure
    def __add__(self, other: int) -> int:
        return other + 1

    @Pure
    def __radd__(self, other: int) -> int:
        return other + 10

    def __iadd__(self, other: int) -> 'K':
        Ensures(Result() is self)
        return self

    @Pure
    def __lt__(self, other: int) -> bool:
        return True

    @Pure
    def __getitem__(self, index: int) -> int:
        return 1

    @Pure
    def __len__(self) -> int:
        return 1


class L:
    @Pure
    def __add__(self, other: int) -> int:
        return other + 2

    @Pure
    def __radd__(self, other: int) -> int:
        return other + 20

    @Pure
    def __lt__(self, other: int) -> bool:
        return False

    @Pure
    def __ne__(self, other: object) -> bool:
        return True

    @Pure
    def __getitem__(self, index: int) -> int:
        return 2

    @Pure
    def __len__(self) -> int:
        return 2


def binary_operators(u: Union[K, L]) -> None:
    assert u + 1 == (2 if isinstance(u, K) else 3)
    assert 1 + u == (11 if isinstance(u, K) else 21)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert u + 1 == 2


def augmented(u: Union[K, L]) -> None:
    n = 1
    n += u
    assert n == (11 if isinstance(u, K) else 21)
    v: Union[K, L, int] = u
    v += 1
    assert v is u if isinstance(u, K) else v == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert v is u


def comparisons(u: Union[K, L]) -> None:
    assert (u < 1) == isinstance(u, K)
    # L's __ne__, and for K the negation of __eq__
    assert (u != u) == isinstance(u, L)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert not u != u


def subscripts(u: Union[K, L]) -> None:
    assert u[0] == len(u)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert u[0] == 1


def optional_operand(o: Optional[K], p: Optional[Union[K, L]]) -> None:
    Requires(p is None)
    assert o is None or o + 1 == 2
    #:: ExpectedOutput(expression.undefined:value.none)
    assert p + 1 > 0


def tuple_element(t: Tuple[A, C], i: int) -> int:
    Requires(0 <= i and i < 2)
    Ensures(Result() == i + 1)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 1)
    return t[i].P()


class PBase:
    def __init__(self) -> None:
        self.f = 0
        Fold(self.inv())
        Ensures(self.inv())

    @Predicate
    def inv(self) -> bool:
        return Acc(self.f)


class PA(PBase):
    pass


class PB(PBase):
    pass


def predicate_family(u: Union[PA, PB]) -> None:
    Requires(Acc(u.inv(), 1/2))
    Ensures(Acc(u.inv(), 1/2))
