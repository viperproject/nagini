# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from typing import List


class Super:
    pass


def test_constr() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    super_list = [super1, super2, super3]
    empty_list = [] # type: List[Super]


def test_alternate_constr() -> None:
    a = list()  # type: List[int]
    assert len(a) == 0
    assert 6 not in a
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert 2 in a


def test_constr_arg() -> None:
    l1 = [1,2,3]
    l2 = list(l1)
    assert 2 in l2
    assert l2[2] == 3
    l1[0] = 5
    assert l2[0] == 1
    l2[1] = 7
    assert l1[1] == 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert 8 in l2


def test_len() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    super_list = [super1, super2, super3]
    Assert(len(super_list) == 3)
    empty_list = [] # type: List[Super]
    Assert(len(empty_list) == 0)
    Assert(len([]) == 0)
    Assert(len([super1]) == 1)
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(len([super1]) == 0)

def test_in() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    mylist = [super1, super2, super3]
    super4 = Super()
    Assert(super1 in mylist)
    Assert(not (super4 in mylist))
    Assert(super2 in mylist)
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(super4 in mylist)

def test_subscript() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    mylist = [super1, super2, super3]
    Assert(mylist[1] == super2)
    Assert(mylist[2] == super3)
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(mylist[0] == super3)

def test_assign() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    mylist = [super1, super2, super3]
    Assert(mylist[1] == super2)
    Assert(mylist[2] == super3)
    mylist[2] = mylist[0]
    Assert(mylist[1] == super2)
    Assert(mylist[2] == super1)
    Assert(len(mylist) == 3)
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(mylist[0] == super3)

def test_append() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    mylist = [super1, super2, super3]
    Assert(len(mylist) == 3)
    super4 = Super()
    Assert(not (super4 in mylist))
    mylist.append(super4)
    Assert(len(mylist) == 4)
    Assert(super4 in mylist)
    Assert(mylist[3] == super4)
    Assert(mylist[2] == super3)
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(mylist[0] == super4)

def test_insert() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    mylist = [super1, super2]
    Assert(len(mylist) == 2)
    # Insert in the middle
    super4 = Super()
    mylist.insert(1, super4)
    Assert(len(mylist) == 3)
    Assert(mylist[0] == super1)
    Assert(mylist[1] == super4)
    Assert(mylist[2] == super2)
    # Insert at the beginning
    mylist.insert(0, super3)
    Assert(len(mylist) == 4)
    Assert(mylist[0] == super3)
    Assert(mylist[1] == super1)
    # Insert with negative index (from end)
    super5 = Super()
    mylist.insert(-1, super5)
    Assert(len(mylist) == 5)
    Assert(mylist[3] == super5)
    Assert(mylist[4] == super2)
    # Insert past the end (should append)
    super6 = Super()
    mylist.insert(100, super6)
    Assert(len(mylist) == 6)
    Assert(mylist[5] == super6)
    # Insert with negative index past the beginning (should prepend, no wrap)
    super7 = Super()
    mylist.insert(-100, super7)
    Assert(len(mylist) == 7)
    Assert(mylist[0] == super7)
    Assert(mylist[1] == super3)
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(mylist[0] == super1)


def test_extend() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    super4 = Super()
    mylist = [super1, super2]
    mylist2 = [super3, super4]
    mylist.extend(mylist2)
    assert len(mylist) == 4
    assert len(mylist2) == 2
    assert mylist2[0] is super3
    assert mylist[0] is super1
    assert mylist[2] is super3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert super1 in mylist2


def test_add() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    super4 = Super()
    mylist = [super1, super2]
    mylist2 = [super3, super4]
    mylist3 = mylist + mylist2
    assert len(mylist) == 2
    assert len(mylist2) == 2
    assert len(mylist3) == 4
    assert mylist[0] is super1
    assert mylist2[0] is super3
    assert mylist3[0] is super1
    assert mylist3[2] is super3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert super3 in mylist


def test_mul() -> None:
    super1 = Super()
    super2 = Super()
    mylist = [super1, super2]
    newlist = mylist * 3
    assert len(mylist) == 2
    assert len(newlist) == 6
    assert mylist[0] is super1
    assert newlist[0] is super1
    assert newlist[2] is super1
    assert newlist[5] is super2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert mylist[1] is super1


def test_copy() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    mylist = [super1, super2, super3]
    mylist2 = mylist.copy()
    assert len(mylist2) == 3
    assert mylist2[0] is super1
    assert mylist2[1] is super2
    assert mylist2[2] is super3
    mylist.append(super1)
    assert len(mylist) == 4
    assert len(mylist2) == 3
    mylist2[0] = super3
    assert mylist[0] is super1
    assert mylist2[0] is super3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert mylist2[1] is super3


def test_clear() -> None:
    mylist = [Super()]
    mylist.clear()
    assert len(mylist) == 0
    mylist.append(Super())
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert len(mylist) == 0


def test_remove() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    mylist = [super1, super2, super3]
    mylist.remove(super2)
    assert len(mylist) == 2
    assert mylist[0] is super1
    assert mylist[1] is super3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert mylist[0] is super2


def test_index() -> None:
    super1 = Super()
    super2 = Super()
    super3 = Super()
    mylist = [super1, super2, super3, super1]
    assert mylist.index(super1) == 0
    assert mylist.index(super2) == 1
    assert mylist.index(super3) == 2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert mylist.index(super1) == 3


def test_eq1() -> None:
    l1: list[int] = [1,2,3]
    l2: list[int] = [1,2,3]

    assert l1 == l2
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert l1 is l2

def test_eq2() -> None:
    l1: list[int] = [1,2]
    l2: list[int] = [1,2,3]

    assert l1 != l2
    l1.append(3)
    assert l1 == l2
    l2.append(4)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert l1 == l2


class Entry:
    def __init__(self, item: int) -> None:
        self.item = item
        Ensures(Acc(self.item) and self.item == item)

    @Pure
    def get(self) -> int:
        Requires(Acc(self.item))
        return self.item


def test_pop_result() -> None:
    entries = [Entry(1), Entry(2), Entry(3)]
    assert entries.pop().item == 3
    assert entries.pop().get() == 2
    xs = [1, 2]
    assert xs.pop() + 1 == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert entries.pop().item == 2


def test_repeat_int_first(n: int) -> None:
    Requires(n > 0)
    xs = n * [7, 8]
    assert len(xs) == 2 * n
    assert xs[1] == 8
    assert len(n * 'ab') == 2 * n
    assert len(n * b'ab') == 2 * n
    n *= 3
    assert len((n - 3 * n) * [1]) == 0
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert xs[0] == 8


def test_unpack_list(xs: List[int]) -> None:
    Requires(Acc(list_pred(xs)) and len(xs) == 2)
    a, b = list(xs)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert False

# TODO
# def test_index_to_elem(l: list[int]) -> None:
#     Requires(list_pred(l))
#     Requires(Forall(int, lambda j: (Implies(0 <= j and j < len(l), 0 <= l[j] and l[j] < 256), [[l[j]]])))

#     assert Forall(l, lambda el: 0 <= el and el < 256)

#     #:: ExpectedOutput(assert.failed:assertion.false)
#     assert Forall(l, lambda el: 0 <= el and el < 255)
