# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List
import random
import random as rnd
from random import randrange as rr, seed


def randrange(n: int) -> int:
    Ensures(Result() == n)
    return n


def draws() -> None:
    random.seed(0)
    x = random.randrange(2000)
    y = rnd.randrange(-500, 500)
    z = rr(5, None)
    Assert(0 <= x and x < 2000 and -500 <= y and y < 500 and 0 <= z and z < 5)
    assert randrange(7) == 7
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(x < 1999)


def fresh() -> None:
    seed(1)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert random.randrange(10) == random.randrange(10)


def loop() -> None:
    heap = []  # type: List[int]
    i = 0
    while i < 100:
        Invariant(Acc(list_pred(heap)))
        Invariant(0 <= i and i <= 100 and len(heap) == i)
        Invariant(Forall(int, lambda j: Implies(0 <= j and j < len(heap), 0 <= heap[j] and heap[j] < 2000)))
        heap.append(random.randrange(2000))
        i += 1
    Assert(len(heap) == 100 and 0 <= heap[0])
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(heap[0] < 1000)


def empty() -> None:
    #:: ExpectedOutput(call.precondition:assertion.false)
    random.randrange(0)


def empty_range() -> None:
    #:: ExpectedOutput(call.precondition:assertion.false)
    rr(5, 5)


def draw() -> int:
    Ensures(0 <= Result() and Result() < 3)
    return random.randrange(3)


top = random.randrange(3)
assert top < 3
dep = draw()
assert dep < 3
