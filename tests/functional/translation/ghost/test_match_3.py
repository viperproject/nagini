# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def rebind_ghost(a: int) -> int:
    y: GInt = 0
    #:: ExpectedOutput(invalid.program:invalid.ghost.match)
    match a:
        case y:
            pass
    return a
