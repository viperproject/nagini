# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import List, Optional, Tuple, Union
from nagini_contracts.contracts import *


class Span:
    def __init__(self) -> None:
        Ensures(Acc(self.ends) and self.ends is None)
        self.ends: Optional[Tuple[int, int]] = None


def width(s: Span) -> int:
    Requires(Acc(s.ends, 1/2))
    Ensures(Acc(s.ends, 1/2))
    Ensures(Implies(s.ends is not None, Result() == s.ends[1] - s.ends[0]))
    if s.ends is None:
        return 0
    start, end = s.ends
    return end - start


def nested(t: Optional[Tuple[int, Tuple[bool, int]]]) -> int:
    Ensures(Implies(t is not None, Result() == t[1][1]))
    if t is None:
        return 0
    a, (b, c) = t
    return c


def in_cases(t: Union[Tuple[int, int], Tuple[str, int]]) -> int:
    Ensures(Result() == t[1])
    a, b = t
    return b


def wrong_item(t: Optional[Tuple[int, int]]) -> int:
    Requires(t is not None)
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == t[0])
    if t is None:
        return 0
    a, b = t
    return b


def starred(t: Optional[Tuple[int, int, int]]) -> int:
    Ensures(Implies(t is not None, Result() == t[2]))
    if t is None:
        return 0
    a, *rest = t
    return rest[1]


def of_list(xs: Optional[List[int]]) -> int:
    Requires(Implies(xs is not None, Acc(list_pred(xs)) and len(xs) == 2))
    Ensures(Implies(xs is not None, Acc(list_pred(xs)) and len(xs) == 2 and Result() == xs[1]))
    if xs is None:
        return 0
    a, b = xs
    return b


def of_range() -> int:
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(Result() == 3)
    a, b = range(3, 5)
    assert a == 3
    return b
