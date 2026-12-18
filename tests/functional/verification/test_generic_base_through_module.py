# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from typing import TypeVar
from nagini_contracts.contracts import *
import resources.import_for_00266 as other

U = TypeVar('U')


class IntFoo(other.foo[int]):
    def get(self) -> int:
        Requires(Acc(self.value))
        return self.value


class Sub(other.foo[U]):
    def get(self) -> U:
        Requires(Acc(self.value))
        Ensures(Acc(self.value) and Result() is self.value)
        return self.value


def client(b: IntFoo, s: Sub[str]) -> None:
    Requires(Acc(b.value) and Acc(s.value))
    assert isinstance(b.get(), int)
    assert isinstance(s.get(), str)
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert isinstance(s.get(), int)
