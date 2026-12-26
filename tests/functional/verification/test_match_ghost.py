# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def ghost_match(a: int, g: GInt) -> int:
    Ensures(Result() == a)
    seen: GInt = 0
    match a, g:
        case 0, y if y > 3:
            seen = y
        case x, _:
            seen = x
    Assert(Implies(a == 0 and g > 3, seen == g))
    Assert(Implies(a != 0, seen == a))
    #:: ExpectedOutput(assert.failed:assertion.false)
    Assert(seen == a)
    return a


def not_terminating(g: GInt) -> None:
    match g:
        case 0:
            i: GInt = 0
            #:: ExpectedOutput(leak_check.failed:loop_context.has_unsatisfied_obligations)
            while i >= 0:
                i = i + 1
        case _:
            pass
