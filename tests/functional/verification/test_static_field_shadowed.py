# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class E:
    size = 4


class F(E):
    def __init__(self) -> None:
        self.size = 10
        Ensures(Acc(self.size) and self.size == 10)


f = F()
e: E = f
#:: ExpectedOutput(assert.failed:assertion.false)
assert e.size == 4
