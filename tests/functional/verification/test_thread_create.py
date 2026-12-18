# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import Optional, TypeVar

from nagini_contracts.contracts import *
from nagini_contracts.thread import Thread, MayStart, getArg, getMethod
from nagini_contracts.obligations import MustTerminate


class Cell:
    def __init__(self) -> None:
        self.val = 0
        Ensures(Acc(self.val) and self.val == 0)

    def incr(self, n: int) -> None:
        Requires(Acc(self.val))
        Ensures(Acc(self.val) and self.val == Old(self.val) + n)
        self.val = self.val + n


C = TypeVar('C', bound=Cell)


def decr(c: Cell, n: int) -> int:
    Requires(Acc(c.val))
    Requires(MustTerminate(2))
    Ensures(Acc(c.val) and c.val == Old(c.val) - n)
    c.val = c.val - n
    return c.val


def client_create(b: bool) -> Thread:
    Ensures(MayStart(Result()))
    Ensures(Implies(b, getArg(Result(), 1) is 3))
    Ensures(Implies(not b, getArg(Result(), 1) is 6))
    Ensures(Implies(not b, getMethod(Result()) == decr))
    #:: ExpectedOutput(postcondition.violated:assertion.false)
    Ensures(getArg(Result(), 2) is None)
    cl = Cell()
    if b:
        t = Thread(None, target=cl.incr, args=(3,))
    else:
        t = Thread(target=decr, group=None, args=(cl, 6))
    return t

def client_create_group_not_none() -> Thread:
    cl = Cell()
    #:: ExpectedOutput(thread.creation.failed:assertion.false)
    t = Thread(object(), target=cl.incr, args=(3,))
    return t


def client_create_wrong_arg(b: bool) -> Thread:
    cl = Cell()
    if b:
        t = Thread(None, cl.incr, 'some_name', (3,))
    else:
        #:: ExpectedOutput(thread.creation.failed:invalid.argument.type)
        t = Thread(None, decr, args=(cl, cl))
    return t


def client_optional_receiver(cl: Optional[Cell]) -> Thread:
    Requires(cl is not None)
    Ensures(MayStart(Result()))
    return Thread(None, target=cl.incr, args=(3,))


def reset(c: C) -> None:
    Requires(Acc(c.val))
    c.val = 0


def client_create_wrong_receiver() -> None:
    #:: ExpectedOutput(thread.creation.failed:invalid.argument.type)
    t = Thread(None, target=Cell.incr, args=(object(), 3))


def client_create_out_of_bound() -> None:
    #:: ExpectedOutput(thread.creation.failed:invalid.argument.type)
    t = Thread(None, target=reset, args=(object(),))


def add(a: int, b: int) -> None:
    pass


def client_create_two_wrong(x: object, y: object) -> None:
    Requires(not isinstance(x, int) and not isinstance(y, int))
    #:: ExpectedOutput(thread.creation.failed:invalid.argument.type)
    t = Thread(None, target=add, args=(x, y))
