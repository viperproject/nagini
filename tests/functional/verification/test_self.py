# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *
from nagini_contracts.obligations import MustTerminate
from nagini_contracts.thread import Thread
from typing import Generic, Optional, Self, Type, TypeVar


T = TypeVar('T')
U = TypeVar('U')
M = TypeVar('M', bound='Maker')


class A:
    def __init__(self) -> None:
        self.n = 0
        Ensures(Acc(self.n) and self.n == 0)

    def me(self) -> Self:
        Ensures(Result() is self)
        return self

    def same_n(self, o: Self) -> bool:
        Requires(Acc(self.n) and Acc(o.n))
        Ensures(Acc(self.n) and Acc(o.n))
        Ensures(Result() == (o.n == self.n))
        return o.n == self.n

    def first(self, o: Self) -> Self:
        Ensures(Result() is self)
        return self

    def second(self, o: Self) -> Self:
        Ensures(Result() is o)
        return o

    def same(self, o: Optional[Self]) -> bool:
        Ensures(Result() == (o is self))
        return o is self

    def second_wrong(self, o: Self) -> Self:
        #:: ExpectedOutput(postcondition.violated:assertion.false)||ExpectedOutput(postcondition.violated:assertion.false,L1)
        Ensures(Result() is self)
        return o


#:: Label(L1)
class B(A):
    def only_b(self) -> int:
        Ensures(Result() == 3)
        return 3


def client() -> None:
    b = B()
    y = b.me()
    assert y is b
    assert y.only_b() == 3
    assert isinstance(b.second(B()), B)
    assert b.same(y)
    assert not b.same(None)


def client_wrong() -> None:
    b = B()
    y = b.me()
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert not isinstance(y, B)


def read_through_me(a: A) -> int:
    Requires(Acc(a.n))
    Ensures(Acc(a.n) and Result() == a.n)
    return a.me().n


@Pure
def ident(o: U) -> U:
    return o


def subclass_through_me(b: B) -> None:
    assert b.me().only_b() == 3
    assert ident(b).me().only_b() == 3
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert b.me().only_b() == 4


class G(Generic[T]):
    def __init__(self, v: T) -> None:
        self.v = v
        Ensures(Acc(self.v) and self.v is v)

    def me(self) -> Self:
        Ensures(Result() is self)
        return self

    @Pure
    def get(self) -> T:
        Requires(Acc(self.v))
        return self.v

    @Pure
    def __neg__(self) -> Self:
        return self

    @property
    def itself(self) -> Self:
        return self


def generic_self(g: G[int]) -> int:
    Requires(Acc(g.v) and g.v == 2)
    Ensures(Acc(g.v) and Result() == 6)
    assert g.me() is g
    return (-g).get() + g.itself.v + 2


class P:
    def __init__(self) -> None:
        self.n = 1
        Ensures(Acc(self.n) and self.n == 1)

    @property
    def itself(self) -> Self:
        return self


def property_self(p: P) -> int:
    Requires(Acc(p.n))
    Ensures(Acc(p.n) and Result() == p.n)
    return p.itself.n


class Node:
    def __init__(self) -> None:
        self.next: Optional[Self] = None
        Ensures(Acc(self.next) and self.next is None)

    def link(self, n: Self) -> None:
        Requires(Acc(self.next))
        Requires(MustTerminate(1))
        Ensures(Acc(self.next) and self.next is n)
        self.next = n


class SubNode(Node):
    @Pure
    def only_sub(self) -> int:
        return 3


def chain() -> None:
    s = SubNode()
    t = SubNode()
    s.link(t)
    n = s.next
    assert n is not None
    assert n.only_sub() == 3


def set_next(n: Node) -> None:
    Requires(MaySet(n, 'next'))
    Ensures(Acc(n.next))
    n.next = None


def sub_next(s: SubNode) -> int:
    Requires(Acc(s.next) and s.next is not None)
    Ensures(Acc(s.next) and Result() == 3)
    return s.next.only_sub()


def node_next(n: Node) -> None:
    Requires(Acc(n.next) and n.next is not None)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(n.next, SubNode)


# A thread's target has Self of its own receiver, not of the method that starts it.
class Spawner(Node):
    def spawn(self) -> None:
        a = Node()
        b = Node()
        t = Thread(None, target=a.link, args=(b,))
        t.start(Node.link)
        #:: ExpectedOutput(assert.failed:assertion.false)
        assert isinstance(b, SubNode)


def spawn_and_join() -> None:
    a = SubNode()
    b = SubNode()
    t = Thread(None, target=a.link, args=(b,))
    t.start(Node.link)
    t.join(Node.link)
    assert a.next is b


def spawn_wrong() -> None:
    a = SubNode()
    #:: ExpectedOutput(thread.creation.failed:invalid.argument.type)
    t = Thread(None, target=a.link, args=(Node(),))


def spawn_wrong_receiver() -> None:
    #:: ExpectedOutput(thread.creation.failed:invalid.argument.type)
    t = Thread(None, target=Node.link, args=(object(), Node()))


class Maker:
    @classmethod
    def make(cls) -> Self:
        return cls()

    @classmethod
    def create(cls: Type[M]) -> M:
        return cls()


class SubMaker(Maker):
    @Pure
    def only_sub(self) -> int:
        return 4


def makers() -> None:
    assert SubMaker.make().only_sub() == 4
    assert SubMaker.create().only_sub() == 4
    assert isinstance(Maker.make(), Maker)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(Maker.make(), SubMaker)


class Chain(Generic[T]):
    def __init__(self, v: T) -> None:
        self.v = v
        self.nxt: Optional[Self] = None
        Ensures(Acc(self.v) and self.v is v and Acc(self.nxt) and self.nxt is None)

    def set_nxt(self, c: Self) -> None:
        Requires(Acc(self.nxt))
        Ensures(Acc(self.nxt) and self.nxt is c)
        self.nxt = c


def generic_chain() -> None:
    c = Chain(1)
    d = Chain(2)
    c.set_nxt(d)
    assert c.nxt is d


def generic_next(c: Chain[int]) -> int:
    Requires(Acc(c.nxt) and c.nxt is not None and Acc(c.nxt.v))
    Ensures(Acc(c.nxt) and c.nxt is not None and Acc(c.nxt.v) and Result() == c.nxt.v + 1)
    return c.nxt.v + 1
