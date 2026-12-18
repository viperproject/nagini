# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Dict, List, Optional, Tuple, Union
from nagini_contracts.contracts import *


class A:
    pass


class B:
    pass


class BSub(B):
    pass


class BSubSub(BSub):
    pass


class C:
    pass


def m(u: Union[A, B]) -> Union[A, B]:
    return A()


def m2(u: Union[A, B]) -> Union[A, B]:
    return B()


def m3(u: Union[A, B]) -> Union[A, B]:
    return BSub()


def m4(u: Union[A, B]) -> Union[A, B]:
    return BSubSub()


def m_client() -> None:
    a = A()
    b = B()
    c = C()
    ma = m(a)
    mb = m(b)


def m_client2() -> None:
    a = A()
    b = B()
    c = C()
    ma = m(a)
    mb = m(b)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(ma, A)


def m_client3() -> None:
    a = A()
    b = B()
    c = C()
    ma = m(a)
    mb = m(b)

    if isinstance(ma, A):
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert isinstance(mb, A)


def m_client4() -> None:
    a = A()
    b = B()
    c = C()
    ma = m(a)
    mb = m(b)
    assert isinstance(ma, A) or isinstance(ma, B)
    assert not isinstance(ma, C)


def m_client5() -> None:
    a = A()
    b = B()
    c = C()
    ma = m(a)
    mb = m(b)
    if not isinstance(ma, B):
        assert isinstance(ma, A)


def m5(u: Union[A, B], a: A) -> None:
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert a is not u


def m6(u: Union[C, B], a: A) -> None:
    assert a is not u


class MA:
    def __init__(self) -> None:
        self.x = 5


class MB:
    def __init__(self) -> None:
        self.x = 5

def umm(y: Union[None, MA, MB]) -> int:
    Requires(False)
    return y.x


def bar_union_arguments(n: int | None, d: Dict[str, int | None], k: str) -> Optional[int]:
    Requires(Acc(dict_pred(d)) and k in d)
    xs: List[int | None] = []
    xs.append(n)
    assert len(xs) == 1
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert xs[0] is not None
    return d[k]


def tuple_union(t: Union[Tuple[str], Tuple[int, int]]) -> int:
    Ensures(Result() >= 0)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 1)
    return len(t)


def five(u: Union[A, B, C, MA, MB]) -> None:
    assert not isinstance(u, BSub) or isinstance(u, B)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(u, A)
