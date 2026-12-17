# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.adt import ADT
from nagini_contracts.contracts import *
from nagini_contracts.obligations import MustTerminate
from typing import NamedTuple, cast


@Ghost
class Tree(ADT):
    pass


@Ghost
class Leaf(Tree, NamedTuple('Leaf', [])):
    pass


@Ghost
class Node(Tree, NamedTuple('Node', [('val', int), ('left', Tree), ('right', Tree)])):
    pass


@Ghost
@Pure
def depth(t: Tree, bound: int) -> int:
    Decreases(bound)
    if bound <= 0 or isinstance(t, Leaf):
        return 0
    return 1 + depth(cast(Node, t).left, bound - 1)


@Ghost
def single(v: int) -> Tree:
    Requires(MustTerminate(1))
    Ensures(Result() == Node(v, Leaf(), Leaf()))
    return Node(v, Leaf(), Leaf())


def identity(a: int) -> int:
    Requires(MustTerminate(2))
    Ensures(Result() == a)
    t: Tree = single(a)
    Assert(cast(Node, t).val == a)
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(isinstance(t, Leaf))
    return a
