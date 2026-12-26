# Any copyright is dedicated to the Public Domain.
# http://creativecommons.org/publicdomain/zero/1.0/

from nagini_contracts.contracts import *


def rebind_parameter(a: int, g: GInt) -> int:
    #:: ExpectedOutput(invalid.program:invalid.ghost.match)
    match g:
        case a:
            pass
    return a
