# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class Union:
    def __init__(self) -> None:
        self.count = 0
        Ensures(Acc(self.count) and self.count == 0)


def client() -> None:
    u = Union()
    assert u.count == 0
    #:: ExpectedOutput(assert.failed:assertion.false)
    assert u.count == 1
