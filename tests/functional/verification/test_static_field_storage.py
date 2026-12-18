# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


class A:
    x = 3


class C:
    y = 3


def never(b: bool) -> None:
    Requires(not b)
    if b:
        A.x = 5
        C.y = 4


assert A.x == 3 and C.y == 3
#:: ExpectedOutput(assert.failed:assertion.false)
assert False
