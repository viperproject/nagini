# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List, Optional


class Node:
    def __init__(self, key: int) -> None:
        self.key = key
        self.left = None  # type: Optional[Node]


@Predicate
def tree(n: Node) -> bool:
    return Acc(n.key) and Acc(n.left)


def search(x: Optional[Node], k: int) -> int:
    Requires(Implies(x is not None, tree(x)))
    if x is None or Unfolding(tree(x), x.key == k):
        return k
    return search(Unfolding(tree(x), x.left), k)


def same(k: int) -> int:
    return k


def lengths(x: Node, xs: List[int]) -> int:
    Requires(tree(x) and Acc(list_pred(xs)))
    return len(Unfolding(tree(x), xs)) + same(Unfolding(tree(x), x.key))


class Box:
    def __init__(self, v: int) -> None:
        self.v = v


def boxed(x: Node) -> Box:
    Requires(tree(x))
    return Box(v=Unfolding(tree(x), x.key))


def in_builtin_calls(x: Node) -> int:
    Requires(Acc(tree(x), 1/2))
    Ensures(Acc(tree(x), 1/2))
    ks = list(range(Unfolding(Acc(tree(x), 1/4), x.key)))
    js = [k for k in Unfolding(Acc(tree(x), 1/4), ks)]
    return len(ks) + len(js)


def compared(x: Node, k: int) -> bool:
    Requires(Acc(tree(x), 1/2))
    Ensures(Acc(tree(x), 1/2))
    Ensures(Result() == (k == Unfolding(Acc(tree(x), 1/4), x.key)))
    return k == Unfolding(Acc(tree(x), 1/4), x.key)


def receivers(x: Node, xs: List[int], b: Box) -> int:
    Requires(tree(x) and Acc(list_pred(xs)) and Acc(b.v))
    Requires(Unfolding(tree(x), 0 <= x.key and x.key < len(xs)))
    Unfolding(tree(x), xs).append(3)
    xs[Unfolding(tree(x), x.key)] += 3
    return Unfolding(tree(x), b).v
