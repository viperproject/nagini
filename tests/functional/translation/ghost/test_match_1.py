# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def branch_on_guard(a: int, g: GInt) -> int:
    match a:
        case x if g > 3:
            #:: ExpectedOutput(invalid.program:invalid.ghost.return)
            return 1
    return 0
